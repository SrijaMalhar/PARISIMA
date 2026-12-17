"""Builds web/index.html (the public demo) from template.html, engine.js and the repo's data."""
import json, sys
from pathlib import Path
R = Path(__file__).resolve().parent.parent
real = json.load(open(R / "data/real_cases_v1.json"))
an = json.load(open(R / "results/analysis_hosted.json"))
base = json.load(open(R / "results/baseline_bench299.json"))
NAMES = {"deepseek-v4-flash": "DeepSeek V4 Flash", "qwen3.5-397b": "Qwen3.5-397B", "nemotron-SEA-LION-v4.8-120b-a12b": "Nemotron SEA-LION 120B",
         "gemma-4-31b-it": "Gemma-4-31B", "glm-5.3-flash": "GLM-5.3-flash", "qwen-SEA-LION-v5-397b-a17b-plus": "Qwen SEA-LION v5 397B",
         "glm-5.2": "GLM-5.2", "gemma-4-26b-a4b-it": "Gemma-4-26B", "qwen3.8-27b": "Qwen3.8-27B"}
best = {}
for b in base:
    if b["last_day"] > best.get(b["model"], {"last_day": -1})["last_day"]:
        best[b["model"]] = b
board = [{"name": NAMES[m], "mode": "reads, engine counts" if b["kind"] == "reader" else "computes itself", "v": b["last_day"]} for m, b in sorted(best.items(), key=lambda x: -x[1]["last_day"])]
# PARISIMA's own 4B readers, measured on the same 299 cases with the same scorer (results/headtohead_results.json)
H = json.load(open(R / "results/headtohead_results.json"))["results"]
ours = [("PARISIMA 4B, 1,927 rows", "open, runs on a laptop", H["PARISIMA 4B, verified 1,927"]["last_day"]),
        ("PARISIMA 4B, 1,390 rows", "open, runs on a laptop", H["PARISIMA 4B, verified 1,390"]["last_day"])]
board = [{"name": n, "mode": m, "v": v} for n, m, v in ours] + board + [{"name": "Qwen3.5-4B, untrained", "mode": "the base PARISIMA starts from", "v": H["Qwen3.5-4B base (untrained)"]["last_day"]}]
danger = sorted([{"name": NAMES[m], "direct": an[f"{m}|direct"]["dangerous_errors"], "reader": an[f"{m}|reader"]["dangerous_errors"]} for m in NAMES], key=lambda x: -x["direct"])
assert sum(d["direct"] for d in danger) == 201 and sum(d["reader"] for d in danger) == 33
def k(article, trig, start, events=(), filing=None, asof=None):
    proc = "appeal" if article.startswith("116") else ("application" if article in ("123", "137") else "suit")
    return {"case": {"proceeding": proc, "article": article, "claim": "", "start_event": {"type": trig, "date": start},
            "events": [{"type": t, "date": d, "end_date": e, "note": ""} for t, d, e in events], "filing_date": filing,
            "as_of_date": asof or filing, "missing_facts": []}}
examples = [
    {"label": "Example: appeal saved by certified-copy time", "real": False, "c": k("116(a)", "decree_date", "2025-01-10", [("certified_copy_applied", "2025-01-15", "2025-02-20")], "2025-05-05")},
    {"label": "Example: suit saved by time in the wrong court", "real": False, "c": k("18", "work_done", "2016-04-10", [("prior_proceeding_wrong_court", "2018-11-01", "2019-08-30")], "2019-12-20")},
    {"label": "Example: signed acknowledgment plus the COVID-19 order", "real": False, "c": k("14", "goods_delivered", "2015-02-10", [("acknowledgment_signed", "2017-12-01", None)], "2022-04-15")},
    {"label": "Example: an oral promise does not help", "real": False, "c": k("19", "loan_made", "2019-06-01", [("acknowledgment_unsigned_or_oral", "2021-05-01", None)], "2023-09-01")},
    {"label": "Example: a missing date, so it asks", "real": False, "c": k("54", "date_fixed_for_performance", None, (), "2024-03-01")},
]
realD = [{"id": c["id"], "name": c["name"], "court": c["court"], "decided": c["decided"], "cite": c["cite"], "source": c["source"], "facts": c["facts"],
          "court_verdict": c["court_verdict"], "court_last_day": c["court_last_day"], "reckoner": c["reckoner"], "case": c["case"]} for c in real]
for r in realD:
    r["c"] = r
changes = [{"from": "116(b)", "to": "116", "n": 53}, {"from": "21", "to": "19", "n": 40}, {"from": "54", "to": "55", "n": 32}, {"from": "14", "to": "15", "n": 30},
           {"from": "116(a)", "to": "116", "n": 25}, {"from": "113", "to": "19", "n": 21}, {"from": "22", "to": "19", "n": 15}, {"from": "123", "to": "164", "n": 12}]
tests = [json.loads(l) for l in open(R / "data/test_299.jsonl", encoding="utf-8")]
samples = []
for lang in ("en", "hi", "mr", "ta", "te", "kn", "bn"):
    pick = next(t for t in tests if t["lang"] == lang and t["label"]["status"] != "ask")
    samples.append({"lang": lang, "story": pick["story"]})
from build_replay import build as build_replay
import subprocess
try:
    DATA_AT = subprocess.run(["git", "log", "-1", "--format=%h %cs", "--", "results", "data"], cwd=R, capture_output=True, text=True).stdout.strip()
except Exception:
    DATA_AT = ""
data = {"dataAt": DATA_AT, "rp": build_replay(), "real": [{kk: v for kk, v in r.items() if kk != "c"} for r in realD], "examples": examples, "board": board, "danger": danger, "changes": changes,
        "samples": samples}
G = json.load(open(R / "results/guard_eval.json"))["total"]
assert G["dangerous"] == 33 and G["silent_wrong"] == 36
html = (R / "web/template.html").read_text()
for k, v in {"__GD_STOP__": G["dangerous_stopped"], "__GD_ALL__": G["dangerous"], "__GD_LEFT__": G["dangerous"] - G["dangerous_stopped"],
             "__GW_ALL__": G["silent_wrong"], "__GW_LEFT__": G["silent_wrong"] - G["silent_wrong_stopped"], "__GB__": G["right_blocked"]}.items():
    html = html.replace(k, str(v))
html = html.replace("__ENGINE__", (R / "web/engine.js").read_text().replace("if (typeof module !== \"undefined\") module.exports = PE;", ""))
sys.path.insert(0, str(R / "eval"))
from guard_words import words as guard_words
html = html.replace("__GUARD__", (R / "web/guard.js").read_text().replace("if (typeof module !== \"undefined\") module.exports = makeGuard;", ""))
html = html.replace("__GUARDWORDS__", json.dumps(guard_words(), ensure_ascii=False))
html = html.replace("__DATA__", json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/"))
html = html.replace("const PRE = D.real.map((c) => ({ id: c.id, label:", "const PRE = D.real.map((c) => ({ real: true, id: c.id, label:")
html = html.replace("label: c.name + \" (\" + c.court.replace(\" of India\", \"\").replace(\" (3 judges)\", \"\") + \", \" + c.decided.slice(0, 4) + \")\", c }))",
                    "label: c.name + \" (\" + c.court.replace(\" of India\", \"\").replace(\" (3 judges)\", \"\") + \", \" + c.decided.slice(0, 4) + \")\", c: c }))")
(R / "web/index.html").write_text(html)
(R / "release/live_space/index.html").write_text(html)
(R / "release/space/index.html").write_text(html)
print("wrote web/index.html", len(html) // 1024, "KB")
