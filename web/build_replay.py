"""Data for the demo's replay and benchmark explorer, built from answers saved in results/ (no model runs here).

For every account in PARISIMA-Bench (299), the 23 real-judgment accounts and the 30 out-of-scope accounts, this keeps the
client's words, where each date sits in them (the guard's own date reader), the case file each reader wrote, the guard's
verdict on it and the scorer's verdict against the gold label. The page replays those saved answers step by step; the
numbers it shows are the same ones the scorers in eval/ report, and build() asserts that they are.
"""
import json, sys
from pathlib import Path

R = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(R), str(R / "eval")]
from analyze import judge          # noqa: E402
from score import parse_json       # noqa: E402
from guard import check, DIGITS, PATTERNS, _MONTH_OF   # noqa: E402
from real_judgments_score import score as score_real   # noqa: E402
from datetime import date          # noqa: E402

load = lambda p: [json.loads(l) for l in open(R / p, encoding="utf-8") if l.strip()]
js = lambda p: json.loads((R / p).read_text(encoding="utf-8"))


def spans(text):
    """[start, end, iso] for every date the guard can read in the account (same patterns, same digit folding)."""
    t = (text or "").translate(DIGITS)   # one character for one, so offsets match the original text
    out = []
    for kind, rx in PATTERNS:
        for m in rx.finditer(t):
            try:
                if kind == "dmy":
                    d = date(int(m.group(3)), int(m.group(2)), int(m.group(1)))
                elif kind == "ymd":
                    d = date(int(m.group(1)), int(m.group(2)), int(m.group(3)))
                elif kind == "d_month_y":
                    d = date(int(m.group(3)), _MONTH_OF[m.group(2).lower()], int(m.group(1)))
                else:
                    d = date(int(m.group(3)), _MONTH_OF[m.group(1).lower()], int(m.group(2)))
            except (ValueError, KeyError):
                continue
            if not any(s < m.end() and m.start() < e for s, e, _ in out):
                out.append([m.start(), m.end(), d.isoformat()])
    return sorted(out)


def slim(case):
    """The case file as the reader wrote it, without empty notes, so the page stays small."""
    if not isinstance(case, dict):
        return None
    c = json.loads(json.dumps(case, ensure_ascii=False))
    for e in c.get("events") or []:
        if isinstance(e, dict) and not e.get("note"):
            e.pop("note", None)
    return c


def gl(label):
    return {k: label.get(k) for k in ("status", "last_day", "verdict", "margin_days")}


def answer(text, gold, story, kind="reader", secs=None):
    o = parse_json(text) if text else None
    j = judge(kind, text, gold)
    g = check(o, story) if o is not None else {"ok": False, "problems": ["no readable case file"]}
    return {"c": slim(o), "raw": None if o is not None else (text or "")[:400], "g": g["ok"], "gp": g["problems"],
            "ok": bool(j["last_day_ok"]), "dg": bool(j.get("dangerous")), "ld": j["last_day"], "v": j["verdict"], "why": j.get("cause"), "s": secs}


def build():
    test = load("data/test_299.jsonl")
    P = js("results/candidates/answers_parisima-1927_bench299.json")
    Q = js("results/gguf/answers_parisima-1927-q4_bench299.json")
    B = js("results/gguf/answers_base-4b-fair_bench299.json")
    hosted = load("results/baseline_answers_299x18.jsonl")
    DS = {x["case_id"]: x["text"] for x in hosted if x["model"] == "deepseek-v4-flash" and x["kind"] == "reader"}
    bench = []
    for t in test:
        bench.append({"id": t["id"], "lang": t["lang"], "story": t["story"], "sp": spans(t["story"]), "gold": slim(t["case"]), "gl": gl(t["label"]),
                      "a": {"p": answer(P[t["id"]]["answer"], t, t["story"], secs=P[t["id"]].get("seconds")), "b": answer(B[t["id"]]["answer"], t, t["story"], secs=B[t["id"]].get("seconds")),
                            "d": answer(DS.get(t["id"], ""), t, t["story"])}})
    q_ok = [judge("reader", Q[t["id"]]["answer"], t)["last_day_ok"] for t in test]
    n = lambda k: sum(x["a"][k]["ok"] for x in bench)
    assert (n("p"), n("b"), n("d"), sum(q_ok)) == (298, 116, 174, 286), (n("p"), n("b"), n("d"), sum(q_ok))

    # every hosted model, both modes, from the published per-case table (same order as test_299)
    pc = js("results/baseline_percase_lastday.json")
    assert pc["ids"] == [t["id"] for t in test]
    rows = [{"k": "p", "name": "PARISIMA 4B", "sub": "released reader, full precision", "ours": True, "bits": "".join("1" if x["a"]["p"]["ok"] else "0" for x in bench)},
            {"k": "q", "name": "PARISIMA 4B, 4-bit", "sub": "2.74 GB, laptop CPU, no GPU", "ours": True, "bits": "".join("1" if v else "0" for v in q_ok)},
            {"k": "b", "name": "Qwen3.5-4B, untrained", "sub": "told the rules, 3 worked examples", "bits": "".join("1" if x["a"]["b"]["ok"] else "0" for x in bench)}]
    NAMES = {"deepseek-v4-flash": "DeepSeek V4 Flash", "qwen3.5-397b": "Qwen3.5-397B", "nemotron-SEA-LION-v4.8-120b-a12b": "Nemotron SEA-LION 120B",
             "gemma-4-31b-it": "Gemma-4-31B", "glm-5.3-flash": "GLM-5.3-flash", "qwen-SEA-LION-v5-397b-a17b-plus": "Qwen SEA-LION v5 397B",
             "glm-5.2": "GLM-5.2", "gemma-4-26b-a4b-it": "Gemma-4-26B", "qwen3.8-27b": "Qwen3.8-27B"}
    hosted_rows = []
    for m, name in NAMES.items():
        for kind, sub in (("reader", "reads, engine counts"), ("direct", "computes the date itself")):
            bits = pc["last_day_correct"][f"{m}|{kind}"]
            hosted_rows.append({"k": f"{m}|{kind}", "name": name, "sub": sub, "mode": kind, "bits": bits})
    hosted_rows.sort(key=lambda r: -r["bits"].count("1"))
    grid = {"ids": [t["id"] for t in test], "lang": [t["lang"] for t in test], "art": [t["case"]["article"] for t in test],
            "ask": "".join("1" if t["label"]["status"] == "ask" else "0" for t in test), "rows": rows + hosted_rows}

    # 23 accounts written from real judgments
    real = load("data/real_accounts.jsonl")
    RA = {"p": js("results/candidates/answers_parisima-1927_real.json"), "b": js("results/real_judgments/answers_base-4b.json"),
          "q": js("results/real_judgments/answers_parisima-1927-q4-kaggle-cpu.json")}
    sp, _ = score_real(real, RA["p"])
    assert sp["verdict"] == 8, sp["verdict"]
    realrows = []
    for r in real:
        g = {"case": r["case"], "label": r["label"]}
        a = {}
        for k, ans in RA.items():
            x = answer(ans.get(r["id"], {}).get("answer", ""), g, r["story"], secs=ans.get(r["id"], {}).get("seconds"))
            x["vok"] = x["v"] == r["court_verdict"]
            a[k] = x
        realrows.append({"id": r["id"], "lang": r["lang"], "name": r["name"], "court": r["court"], "cv": r["court_verdict"], "cl": r.get("court_last_day"),
                         "story": r["story"], "sp": spans(r["story"]), "gold": slim(r["case"]), "gl": gl(r["label"]), "a": a})
    assert sum(x["a"]["p"]["vok"] for x in realrows) == 8

    # 30 disputes outside the 16 articles: what the released reader did with each
    oos_acc = {o["id"]: o for o in load("data/out_of_scope_30.jsonl")}
    O = js("results/out_of_scope.json")["PARISIMA 4B, verified 1,927 (released)"]
    oos = [{**{k: v for k, v in p.items()}, "lang": oos_acc[p["id"]]["lang"], "story": oos_acc[p["id"]]["story"], "sp": spans(oos_acc[p["id"]]["story"])}
           for p in O["per_account"]]
    return {"bench": bench, "real": realrows, "oos": oos, "oosSum": O["summary"], "grid": grid}


if __name__ == "__main__":
    d = build()
    print(len(json.dumps(d, ensure_ascii=False).encode()) // 1024, "KB")
