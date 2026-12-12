"""Deeper analytics on any set of answers to the 299-case test: the same lens is applied to
the 9 hosted models here and to the 4B models in the Kaggle notebook.

  dangerous error : the answer gives the client MORE time than the law does
                    (a later last day, or "in time / still open" when the truth is late / expired).
                    This is the error that makes a lawyer miss a deadline.
  invented deadline: on the 38 cases where a needed date is missing, the answer still gives a date
                    instead of asking.
  error taxonomy  : for reader answers, the first field that went wrong.
"""
import json, re, sys
from collections import Counter, defaultdict
sys.path[:0] = [__file__.rsplit("/", 2)[0], __file__.rsplit("/", 1)[0]]
from reckoner import reckon
from score import parse_json

ALIVE, DEAD = {"in_time", "open"}, {"late", "expired"}


def norm_art(a):
    return re.sub(r"\s", "", str(a or "")).lower()


def judge(kind, text, gold):
    """Returns a dict describing one answer against one gold case."""
    gc, gl = gold["case"], gold["label"]
    o = parse_json(text) if text else None
    r = {"answered": bool(text), "parsed": o is not None, "last_day_ok": False, "verdict": None, "last_day": None, "cause": None}
    if o is None:
        r["cause"] = "no answer" if not text else "unparseable"
        return r
    if kind == "direct":
        r["verdict"] = str(o.get("verdict") or "").lower() or None
        r["last_day"] = o.get("last_day")
        art_ok = norm_art(o.get("article")) == gc["article"].lower()
    else:
        try:
            rk = reckon(o).to_dict()
        except Exception:
            rk = {"status": "invalid", "verdict": None, "last_day": None}
        r["verdict"] = "ask" if rk.get("status") == "ask" else rk.get("verdict")
        r["last_day"] = rk.get("last_day")
        art_ok = norm_art(o.get("article")) == gc["article"].lower()
    if gl["status"] == "ask":
        r["last_day_ok"] = r["verdict"] == "ask"
    else:
        r["last_day_ok"] = r["last_day"] == gl["last_day"]
    # dangerous: more time than the law gives
    if gl["status"] != "ask":
        later = bool(r["last_day"] and gl["last_day"] and str(r["last_day"]) > gl["last_day"])
        wrong_alive = r["verdict"] in ALIVE and gl["verdict"] in DEAD
        r["dangerous"] = later or wrong_alive
    else:
        r["invented"] = r["verdict"] not in (None, "ask")
    if r["last_day_ok"]:
        return r
    if not art_ok:
        r["cause"] = "wrong article"
    elif kind == "direct":
        r["cause"] = "date arithmetic (article right, last day wrong)"
    else:
        se = o.get("start_event") or {}
        gev = sorted((e["type"], e["date"]) for e in gc["events"])
        oev = sorted((str(e.get("type")), str(e.get("date"))) for e in (o.get("events") or []) if isinstance(e, dict))
        if se.get("date") != gc["start_event"]["date"]:
            r["cause"] = "wrong start date"
        elif oev != gev:
            r["cause"] = "missed or extra pause/restart event"
        elif (o.get("filing_date") or None) != gc["filing_date"] or o.get("as_of_date") != gc["as_of_date"]:
            r["cause"] = "wrong filing or as-of date"
        else:
            r["cause"] = "other"
    return r


def analyse(kind, texts, golds):
    rs = [judge(kind, t, g) for t, g in zip(texts, golds)]
    n = len(rs)
    decided = [r for r, g in zip(rs, golds) if g["label"]["status"] != "ask"]
    asks = [r for r, g in zip(rs, golds) if g["label"]["status"] == "ask"]
    by_lang = defaultdict(list)
    for r, g in zip(rs, golds):
        by_lang[g["lang"]].append(r["last_day_ok"])
    causes = Counter(r["cause"] for r in rs if not r["last_day_ok"])
    art_right = [r for r, g in zip(rs, golds) if g["label"]["status"] != "ask" and r["parsed"] and r["cause"] != "wrong article"]
    return {
        "arith_or_extraction_wrong_given_right_article": sum(not r["last_day_ok"] for r in art_right),
        "right_article_decided": len(art_right),
        "exact_last_day": round(100 * sum(r["last_day_ok"] for r in rs) / n, 1),
        "dangerous_errors": sum(r.get("dangerous", False) for r in decided),
        "dangerous_pct_of_decided": round(100 * sum(r.get("dangerous", False) for r in decided) / len(decided), 1),
        "invented_deadline_on_ask_cases": sum(r.get("invented", False) for r in asks),
        "asked_correctly": sum(r["verdict"] == "ask" for r in asks),
        "ask_cases": len(asks),
        "no_answer": sum(not r["answered"] for r in rs),
        "error_causes": dict(causes.most_common()),
        "exact_last_day_by_lang": {k: round(100 * sum(v) / len(v), 1) for k, v in sorted(by_lang.items())},
    }


if __name__ == "__main__":
    root = __file__.rsplit("/", 2)[0]
    gold = {json.loads(l)["id"]: json.loads(l) for l in open(root + "/data/gold_cases_3000.jsonl")}
    ids = json.load(open(root + "/data/test_ids_299.json"))
    golds = [gold[i] for i in ids]
    by = defaultdict(dict)
    for l in open(root + "/results/baseline_answers_299x18.jsonl"):
        r = json.loads(l); by[(r["model"], r["kind"])][r["case_id"]] = r.get("text") or ""
    out = {}
    for (m, k), d in sorted(by.items()):
        out[f"{m}|{k}"] = analyse(k, [d.get(i, "") for i in ids], golds)
    json.dump(out, open(root + "/results/analysis_hosted.json", "w"), indent=1)
    print(f"{'model|mode':44s} exact  danger  invented/38  asked/38  no-ans  top cause")
    for k, v in sorted(out.items(), key=lambda x: -x[1]["exact_last_day"]):
        top = next(iter(v["error_causes"].items()), ("", 0))
        print(f"{k:44s} {v['exact_last_day']:5.1f}  {v['dangerous_errors']:4d}    {v['invented_deadline_on_ask_cases']:4d}       {v['asked_correctly']:4d}     {v['no_answer']:4d}   {top[0]} ({top[1]})")
