"""Builds parisima_headtohead_kaggle.ipynb: one self-contained notebook (code + 299 test cases embedded)."""
import base64, gzip, json, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
stories_path = Path(sys.argv[1])
gold = {json.loads(l)["id"]: json.loads(l) for l in open(ROOT / "data/gold_cases_3000.jsonl", encoding="utf-8")}
rows = []
for l in open(stories_path, encoding="utf-8"):
    s = json.loads(l)
    g = gold[s["id"]]
    rows.append({"id": s["id"], "lang": g["lang"], "story": s["story"], "case": g["case"], "label": g["label"]})
assert len(rows) == 299, len(rows)
test_jsonl = "\n".join(json.dumps(r, ensure_ascii=False) for r in rows) + "\n"
(ROOT / "data/test_299.jsonl").write_text(test_jsonl, encoding="utf-8")
B64 = base64.b64encode(gzip.compress(test_jsonl.encode("utf-8"), 9)).decode()

READER = open(ROOT / "prompts.py").read().split('READER_INSTRUCTIONS = """')[1].split('"""')[0]
reckoner_src = (ROOT / "reckoner.py").read_text()
score_src = (ROOT / "eval/score.py").read_text()
analyze_src = (ROOT / "eval/analyze.py").read_text()
guard_src = (ROOT / "guard.py").read_text()
SHIFT_B64 = base64.b64encode(gzip.compress((ROOT / "data/test_shifted.jsonl").read_bytes(), 9)).decode()
baseline = json.load(open(ROOT / "results/baseline_bench299.json"))
PERCASE = json.load(open(ROOT / "results/baseline_percase_lastday.json"))
REAL = [c for c in json.load(open(ROOT / "data/real_cases_v1.json")) if c["in_model_test"]]
NAMES = {"deepseek-v4-flash": "DeepSeek V4 Flash", "qwen3.5-397b": "Qwen3.5-397B", "nemotron-SEA-LION-v4.8-120b-a12b": "Nemotron SEA-LION 120B",
         "gemma-4-31b-it": "Gemma-4-31B", "glm-5.3-flash": "GLM-5.3-flash", "qwen-SEA-LION-v5-397b-a17b-plus": "Qwen SEA-LION v5 397B",
         "glm-5.2": "GLM-5.2", "gemma-4-26b-a4b-it": "Gemma-4-26B", "qwen3.8-27b": "Qwen3.8-27B"}
best = {}
for r in baseline:
    m = NAMES.get(r["model"], r["model"])
    if r["last_day"] > best.get(m, (-1,))[0]:
        best[m] = (r["last_day"], r["kind"], r["article"], r["json"], r["last_day_of_completed"], r["done"])

cells = []
def md(s): cells.append({"cell_type": "markdown", "metadata": {}, "source": s})
def code(s): cells.append({"cell_type": "code", "metadata": {}, "execution_count": None, "outputs": [], "source": s})

md("""# PARISIMA head-to-head: can a 4B model trained on verified data beat 9 large hosted models?

**The task.** A client describes an Indian civil dispute in English, Hindi, Marathi, Tamil, Telugu, Kannada or Bengali. The model writes a case-file JSON; the PARISIMA Reckoner (a deterministic rule engine for the Limitation Act, 1963) computes the last day to file and the verdict.

**This notebook** runs three Qwen3.5-4B models on the same 299 test cases the 9 hosted models faced:
1. the untrained base model,
2. PARISIMA trained on 1,390 verified rows,
3. PARISIMA trained on 1,927 verified rows,

and scores them with exactly the same rules as the 9-model baseline. **Headline metric: exact last day.** Every percentage is over all 299 cases; an unparseable answer counts as wrong.

Everything needed is inside this notebook: the Reckoner, the scorer and the 299 test cases. Turn on a GPU (T4 is enough) and run all cells. Decoding is greedy, so results are reproducible.""")
code("!pip -q install -U transformers peft accelerate")
code("%%writefile reckoner.py\n" + reckoner_src)
code("%%writefile score.py\n" + score_src)
code("%%writefile analyze.py\n" + analyze_src)
code("%%writefile guard.py\n" + guard_src)
code("import base64, gzip\nB64 = " + json.dumps(B64) + "\nopen('test_299.jsonl', 'wb').write(gzip.decompress(base64.b64decode(B64)))\nprint('test cases written')")
code("""import json, time, torch
from collections import defaultdict, Counter
from score import score_reader, summarise, parse_json
from analyze import analyse
rows = [json.loads(l) for l in open("test_299.jsonl", encoding="utf-8")]
print(len(rows), "cases |", dict(Counter(r["lang"] for r in rows)), "|", dict(Counter(r["label"]["status"] if r["label"]["status"] == "ask" else r["label"]["verdict"] for r in rows)))

# Sanity check: the gold case files must score 100% through the Reckoner.
assert summarise([score_reader(json.dumps(r["case"]), r["case"], r["label"]) for r in rows])["last_day"] == 100.0
print("Reckoner self-check passed")

BASE = "Qwen/Qwen3.5-4B"
ADAPTERS = {
    "PARISIMA 4B, verified 1,390": "Srija9632/adaption_indian_civil_case_extraction",
    "PARISIMA 4B, verified 1,927": "Srija9632/adaption_indian_civil_dispute_extract",
}
# Ablation (optional): the same 1,390 cases, but trained on Adaption's "enhanced" rewrites instead of the verified completions.
# Export it from Adaption to Kaggle, then attach it here with "Add Input" -> Models; it is picked up automatically.
# Or paste a Hugging Face repo id into ABLATION_HF.
import glob, os
ABLATION_HF = ""
KNOWN = ("36806449", "6edc8fe5")   # Kaggle copies of the two models above, skipped if attached
found = sorted({os.path.dirname(p) for p in glob.glob("/kaggle/input/**/adapter_config.json", recursive=True)})
found = [d for d in found if not any(k in d for k in KNOWN)]
for k, d in enumerate(found):
    ADAPTERS["Ablation: Adaptive Data rewrites" + (f" #{k + 1}" if len(found) > 1 else "")] = d
if ABLATION_HF:
    ADAPTERS["Ablation: Adaptive Data rewrites (HF)"] = ABLATION_HF
print("models to run:", json.dumps(ADAPTERS, indent=1))
MAX_NEW, BATCH = 512, 8
# Extra sections. Each costs GPU time; the base-model pass below prints an estimate so you can switch them off.
RUN_DISTRACTOR, RUN_METAMORPHIC, RUN_CONSISTENCY = True, True, True""")
code("READER_INSTRUCTIONS = " + json.dumps(READER) + "\n\ndef prompt_of(story):\n    return READER_INSTRUCTIONS + \"\\n\\nClient's account:\\n\" + story")
code("""import transformers
from transformers import AutoTokenizer
from peft import PeftModel
# The adapters were trained on Qwen3_5ForConditionalGeneration (see their config.json), so load that exact class:
# a different class names the layers differently and PEFT would silently skip the LoRA weights.
ModelCls = getattr(transformers, "Qwen3_5ForConditionalGeneration", None) or transformers.AutoModelForImageTextToText
tok = AutoTokenizer.from_pretrained(BASE)
tok.padding_side = "left"
if tok.pad_token is None:
    tok.pad_token = tok.eos_token

def load_base(dtype):
    m = ModelCls.from_pretrained(BASE, dtype=dtype, device_map="auto")
    m.eval()
    return m

dtype = torch.bfloat16 if torch.cuda.is_available() and torch.cuda.is_bf16_supported() else torch.float16
base = load_base(dtype)
print("loaded", type(base).__name__, dtype, "on", torch.cuda.device_count(), "GPU(s)")

def chat(p):
    msgs = [{"role": "user", "content": p}]
    try:
        return tok.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True, enable_thinking=False)
    except TypeError:
        return tok.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True)

@torch.no_grad()
def generate_for(model, idx_list):
    texts = {}
    order = sorted(idx_list, key=lambda i: len(rows[i]["story"]))   # length-sorted batches waste less padding
    for k in range(0, len(order), BATCH):
        idx = order[k:k + BATCH]
        enc = tok([chat(prompt_of(rows[i]["story"])) for i in idx], return_tensors="pt", padding=True).to(model.device)
        gen = model.generate(**enc, max_new_tokens=MAX_NEW, do_sample=False, pad_token_id=tok.pad_token_id)
        for i, t in zip(idx, tok.batch_decode(gen[:, enc["input_ids"].shape[1]:], skip_special_tokens=True)):
            texts[i] = t
    return texts

def generate_all(model):
    t = generate_for(model, list(range(len(rows))))
    return [t[i] for i in range(len(rows))]

# fp16 guard: T4 GPUs have no bfloat16, and fp16 can overflow into empty or "!!!!" output. Smoke-test 4 cases first.
smoke = generate_for(base, list(range(4)))
if dtype == torch.float16 and sum(1 for v in smoke.values() if "{" in v) == 0:
    print("fp16 output looks broken, reloading in float32 across all GPUs")
    del base; torch.cuda.empty_cache()
    dtype = torch.float32
    base = load_base(dtype)
    smoke = generate_for(base, list(range(4)))
print("smoke test:", [v[:80] for v in smoke.values()])

from guard import check
from reckoner import reckon

def guard_stats(texts, rows_):
    # What would a client actually be told? Count the deadlines the system gives, before and after the grounding guard.
    c = Counter({k: 0 for k in ("unreadable", "deadlines", "deadlines_right", "dangerous", "deadlines_after_guard",
                                 "right_after_guard", "dangerous_after_guard", "right_blocked")})
    for t, r in zip(texts, rows_):
        o = parse_json(t)
        if o is None:
            c["unreadable"] += 1; continue
        try:
            rk = reckon(o).to_dict()
        except Exception:
            rk = {"status": "invalid"}
        lab = r["label"]
        if rk["status"] != "decided":
            continue
        ok = check(o, r["story"])["ok"]
        right = lab["status"] != "ask" and rk["last_day"] == lab["last_day"]
        dang = lab["status"] != "ask" and (rk["last_day"] > lab["last_day"] or (lab["verdict"] in ("late", "expired") and rk["verdict"] in ("in_time", "open")))
        c["deadlines"] += 1; c["deadlines_right"] += right; c["dangerous"] += dang
        if ok:
            c["deadlines_after_guard"] += 1; c["right_after_guard"] += right; c["dangerous_after_guard"] += dang
        elif right:
            c["right_blocked"] += 1
    c["wrong_deadlines"] = c["deadlines"] - c["deadlines_right"]
    c["wrong_deadlines_after_guard"] = c["deadlines_after_guard"] - c["right_after_guard"]
    c["deadline_right_%"] = round(100 * c["deadlines_right"] / max(1, c["deadlines"]), 1)
    c["deadline_right_after_guard_%"] = round(100 * c["right_after_guard"] / max(1, c["deadlines_after_guard"]), 1)
    return dict(c)

def evaluate(name, texts):
    res = [score_reader(t, r["case"], r["label"]) for t, r in zip(texts, rows)]
    s = summarise(res)
    by_lang = defaultdict(list)
    for r, x in zip(rows, res):
        by_lang[r["lang"]].append(x["last_day"])
    s["last_day_by_lang"] = {k: round(100 * sum(v) / len(v), 1) for k, v in sorted(by_lang.items())}
    s["analysis"] = analyse("reader", texts, rows)
    a = s["analysis"]
    print(f"   dangerous errors (more time than the law gives): {a['dangerous_errors']} | invented a deadline on {a['invented_deadline_on_ask_cases']} of {a['ask_cases']} missing-date cases | error causes: {a['error_causes']}")
    print(f"{name:30s} json {s['json']:5.1f} | article {s['article']:5.1f} | verdict {s['verdict']:5.1f} | EXACT LAST DAY {s['last_day']:5.1f}")
    print("   exact last day by language:", s["last_day_by_lang"])
    g = s["guard"] = guard_stats(texts, rows)
    print(f"   grounding guard: wrong deadlines {g['wrong_deadlines']} -> {g['wrong_deadlines_after_guard']}, dangerous {g['dangerous']} -> {g['dangerous_after_guard']}, "
          f"correct deadlines held back {g.get('right_blocked', 0)} | a deadline given is right {g['deadline_right_%']}% -> {g['deadline_right_after_guard_%']}%")
    return s""")
code("""results, raw = {}, {}
t = time.time()
raw["Qwen3.5-4B base (untrained)"] = generate_all(base)
results["Qwen3.5-4B base (untrained)"] = evaluate("Qwen3.5-4B base (untrained)", raw["Qwen3.5-4B base (untrained)"])
results["Qwen3.5-4B base (untrained)"]["seconds_per_case_T4"] = round((time.time() - t) / len(rows), 2)
json.dump({"results": results, "raw": raw}, open("headtohead_partial.json", "w"), ensure_ascii=False)  # checkpoint
spc = (time.time() - t) / len(rows); n_m = len(ADAPTERS) + 1
print(f"{(time.time() - t) / 60:.1f} min for the base model ({spc:.2f} s per case)")
print(f"Estimated time still to go: trained models {spc * 299 * (n_m - 1) / 60:.0f} min"
      f" | distractor {spc * 129 * n_m / 60:.0f} | metamorphic {spc * 105 * n_m / 60:.0f} | self-consistency about {spc * 299 * 2 / 60:.0f} min."
      " Set RUN_DISTRACTOR / RUN_METAMORPHIC / RUN_CONSISTENCY to False in the settings cell to skip one.")""")
code("""for name, repo in ADAPTERS.items():
    t = time.time()
    model = PeftModel.from_pretrained(base, repo)
    model.eval()
    # Proof the adapter really loaded: LoRA B matrices start at zero, so trained ones must be non-zero.
    lora_b = [p for n, p in model.named_parameters() if "lora_B" in n]
    norm = sum(float(p.detach().float().abs().sum()) for p in lora_b)
    assert lora_b and norm > 0, f"{repo}: LoRA weights did not load"
    print(f"{name}: {len(lora_b)} LoRA matrices loaded, |B| = {norm:.1f}")
    raw[name] = generate_all(model)
    results[name] = evaluate(name, raw[name])
    results[name]["seconds_per_case_T4"] = round((time.time() - t) / len(rows), 2)
    json.dump({"results": results, "raw": raw}, open("headtohead_partial.json", "w"), ensure_ascii=False)  # checkpoint
    base = model.unload()
    print(f"{(time.time() - t) / 60:.1f} min")""")
code("# The 9 hosted models on the same 299 cases, same scoring (best of their two modes: direct, or reader + Reckoner)\nBASELINE = " + json.dumps({m: {"last_day": v[0], "mode": v[1], "article": v[2], "json": v[3], "last_day_of_completed": v[4], "completed": v[5]} for m, v in sorted(best.items(), key=lambda x: -x[1][0])}, indent=1) + """
board = [(k, v["last_day"], "PARISIMA" in k or "base" in k) for k, v in results.items()] + [(k, v["last_day"], False) for k, v in BASELINE.items()]
board.sort(key=lambda x: -x[1])
print("EXACT LAST DAY, 299 cases, 7 languages (a failed or unparseable answer counts as wrong)")
for rank, (k, v, ours) in enumerate(board, 1):
    extra = f"   (hosted API finished {BASELINE[k]['completed']}/299; {BASELINE[k]['last_day_of_completed']:.1f}% of those)" if k in BASELINE else "   <-- 4B, runs locally, answers all 299"
    print(f"{rank:2d}. {v:5.1f}%  {k}{extra}")""")
code("""# Paired check against the best hosted model. DeepSeek V4 Flash (reader + Reckoner) returned an answer for 273 of the
# 299 cases and got the exact last day on 63.7% of those 273. Score our models on exactly the same 273 cases.
DEEPSEEK_UNFINISHED = {f"pj{i:05d}" for i in [63, 81, 135, 165, 231, 246, 324, 327, 351, 360, 393, 417, 453, 489, 546, 579, 606,
                                                696, 717, 720, 723, 756, 774, 858, 870, 873]}
subset = [i for i, r in enumerate(rows) if r["id"] not in DEEPSEEK_UNFINISHED]
assert len(subset) == 273, len(subset)
for name, texts in raw.items():
    hits = sum(score_reader(texts[i], rows[i]["case"], rows[i]["label"])["last_day"] for i in subset)
    results[name]["last_day_on_deepseek_273"] = round(100 * hits / len(subset), 1)
    print(f"{name:30s} exact last day on DeepSeek's 273 finished cases: {100 * hits / len(subset):5.1f}%   (DeepSeek: 63.7%)")""")
code("PERCASE_IDS = " + json.dumps(PERCASE["ids"]))
code("""# How sure are these numbers? Wilson 95% intervals, and exact McNemar tests on the same 299 cases.
from math import comb, sqrt
HOSTED_PERCASE = """ + json.dumps({"DeepSeek V4 Flash (reader)": PERCASE["last_day_correct"]["deepseek-v4-flash|reader"],
                                  "Qwen3.5-397B (direct)": PERCASE["last_day_correct"]["qwen3.5-397b|direct"]}) + """
assert PERCASE_IDS == [r["id"] for r in rows]

def wilson(k, n, z=1.96):
    p = k / n; d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d; h = z * sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return 100 * (c - h), 100 * (c + h)

def mcnemar(a, b):
    # a, b: lists of 0/1 per case. Returns (a right only, b right only, exact two-sided p)
    x = sum(1 for i, j in zip(a, b) if i and not j); y = sum(1 for i, j in zip(a, b) if j and not i)
    n = x + y
    if n == 0: return x, y, 1.0
    k = min(x, y)
    p = min(1.0, 2 * sum(comb(n, i) for i in range(k + 1)) / 2 ** n)
    return x, y, p

flags = {name: [int(score_reader(t, r["case"], r["label"])["last_day"]) for t, r in zip(texts, rows)] for name, texts in raw.items()}
flags.update({k: [int(c) for c in v] for k, v in HOSTED_PERCASE.items()})
print("Exact last day, 95% Wilson interval (n = 299)")
for name, f in flags.items():
    lo, hi = wilson(sum(f), len(f))
    print(f"  {name:32s} {100 * sum(f) / len(f):5.1f}%  [{lo:4.1f} to {hi:4.1f}]")
base_name = "Qwen3.5-4B base (untrained)"
print("\\nMcNemar exact test (cases only one side got right)")
for name in raw:
    if name == base_name: continue
    for other in [base_name] + list(HOSTED_PERCASE):
        x, y, pv = mcnemar(flags[name], flags[other])
        print(f"  {name} vs {other}: {x} vs {y}, p = {pv:.2g}")
        results[name][f"mcnemar_vs_{other}"] = {"only_this_right": x, "only_other_right": y, "p": pv}

# The ablation question: does Adaption's LLM-judged win rate agree with exact correctness?
# AutoScientist's judge (Gemini 3.1 Pro) gave the verified 1,390 model 68.5% and the model trained on the
# Adaptive Data rewrites 89.1%, although the rewrites changed or erased the legal article in 473 of 1,390 rows (34%).
JUDGE_WIN_RATE = {"PARISIMA 4B, verified 1,390": 68.5}
for name in raw:
    if name.startswith("Ablation"):
        JUDGE_WIN_RATE[name] = 89.1
        ref = "PARISIMA 4B, verified 1,390"
        x, y, pv = mcnemar(flags[ref], flags[name])
        print(f"\\nABLATION | judge win rate: verified {JUDGE_WIN_RATE[ref]}% vs rewrites {JUDGE_WIN_RATE[name]}%"
              f" | exact last day: verified {100 * sum(flags[ref]) / 299:.1f}% vs rewrites {100 * sum(flags[name]) / 299:.1f}%"
              f" | only verified right {x}, only rewrites right {y}, McNemar p = {pv:.2g}")
        results[name]["judge_win_rate"] = 89.1
        results[name]["mcnemar_vs_verified_1390"] = {"only_verified_right": x, "only_ablation_right": y, "p": pv}""")
md("""## Does it know when it does not know?
The best trained model answers each case 4 more times with sampling (temperature 0.7). The Reckoner turns every answer into an outcome. If the answers disagree, the system asks a lawyer instead of giving a deadline. The table shows how many deadlines it still gives (coverage) and how often they are right, at each level of agreement. The last row uses the grounding guard alone.""")
code("""K = 4
def outcome(t):
    o = parse_json(t)
    if o is None:
        return ("unreadable", None)
    try:
        rk = reckon(o).to_dict()
    except Exception:
        return ("invalid", None)
    return (rk["status"], rk.get("last_day"))
if RUN_CONSISTENCY:
    best = max([n for n in raw if n in ADAPTERS], key=lambda n: results[n]["last_day"])
    m = PeftModel.from_pretrained(base, ADAPTERS[best]); m.eval()
    torch.manual_seed(0)
    samples = {}
    order = sorted(range(len(rows)), key=lambda i: len(rows[i]["story"]))
    t0 = time.time()
    with torch.no_grad():
        for k in range(0, len(order), 4):
            b = order[k:k + 4]
            enc = tok([chat(prompt_of(rows[i]["story"])) for i in b], return_tensors="pt", padding=True).to(m.device)
            g = m.generate(**enc, max_new_tokens=MAX_NEW, do_sample=True, temperature=0.7, top_p=0.95,
                           num_return_sequences=K, pad_token_id=tok.pad_token_id)
            dec = tok.batch_decode(g[:, enc["input_ids"].shape[1]:], skip_special_tokens=True)
            for j, i in enumerate(b):
                samples[i] = dec[j * K:(j + 1) * K]
    base = m.unload()
    print(f"{best}: {K} samples per case in {(time.time() - t0) / 60:.1f} min")
    curve = []
    for need in (K + 1, K, K - 1, 0):
        given = right = dang = 0
        for i, r in enumerate(rows):
            g0 = outcome(raw[best][i])
            agree = 1 + sum(outcome(t) == g0 for t in samples[i])
            o = parse_json(raw[best][i])
            if g0[0] == "decided" and o is not None and check(o, r["story"])["ok"] and agree >= need:
                lab = r["label"]
                given += 1
                right += lab["status"] != "ask" and g0[1] == lab["last_day"]
                dang += lab["status"] != "ask" and g0[1] > lab["last_day"]
        row = {"rule": f"{need} of {K + 1} answers agree" if need else "grounding guard only", "deadlines_given": given,
               "coverage_%": round(100 * given / len(rows), 1), "right_when_given_%": round(100 * right / max(1, given), 1), "later_than_the_law": dang}
        curve.append(row); print(row)
    results[best]["self_consistency"] = curve""")
code("""# Robustness: add one irrelevant dated sentence to every English account (a wedding, an office move).
# A good reader ignores it; a weak one may take it as the start date or the filing date.
import random, re
from datetime import date as _d, timedelta as _td
rng = random.Random(7)
TEMPL = ["My cousin's wedding was on {d}, so the whole family was busy around then.",
         "Our office moved to a new building on {d}.",
         "My son's school admission was done on {d}."]
def case_dates(c):
    ds = {c["start_event"]["date"], c["filing_date"], c["as_of_date"]}
    for e in c["events"]:
        ds |= {e["date"], e.get("end_date")}
    return {x for x in ds if x}
def distract(r):
    known = case_dates(r["case"]); anchor_day = _d.fromisoformat(r["case"]["as_of_date"])
    while True:
        d = anchor_day - _td(days=rng.randrange(30, 900))
        if d.isoformat() not in known:
            break
    parts = re.split(r"(?<=[.!?])\\s+", r["story"], maxsplit=1)
    extra = rng.choice(TEMPL).format(d=d.strftime("%d.%m.%Y"))
    return parts[0] + " " + extra + ((" " + parts[1]) if len(parts) > 1 else "")
eng = [i for i, r in enumerate(rows) if r["lang"] == "en"]
distracted = {i: distract(rows[i]) for i in eng}

@torch.no_grad()
def gen_stories(model, idx, stories):
    out = {}
    order = sorted(idx, key=lambda i: len(stories[i]))
    for k in range(0, len(order), BATCH):
        b = order[k:k + BATCH]
        enc = tok([chat(prompt_of(stories[i])) for i in b], return_tensors="pt", padding=True).to(model.device)
        g = model.generate(**enc, max_new_tokens=MAX_NEW, do_sample=False, pad_token_id=tok.pad_token_id)
        for i, t in zip(b, tok.batch_decode(g[:, enc["input_ids"].shape[1]:], skip_special_tokens=True)):
            out[i] = t
    return out

robust = {}
for name, repo in ({"Qwen3.5-4B base (untrained)": None, **ADAPTERS} if RUN_DISTRACTOR else {}).items():
    m = base if repo is None else PeftModel.from_pretrained(base, repo)
    m.eval()
    outs = gen_stories(m, eng, distracted)
    clean = sum(score_reader(raw[name][i], rows[i]["case"], rows[i]["label"])["last_day"] for i in eng)
    noisy = sum(score_reader(outs[i], rows[i]["case"], rows[i]["label"])["last_day"] for i in eng)
    robust[name] = {"clean": round(100 * clean / len(eng), 1), "with_distractor": round(100 * noisy / len(eng), 1), "n": len(eng)}
    print(f"{name:30s} exact last day on {len(eng)} English accounts: clean {robust[name]['clean']}%  ->  with a distractor date {robust[name]['with_distractor']}%")
    if repo is not None:
        base = m.unload()
results["robustness_distractor"] = robust""")
md("""## Metamorphic test: move every date
The same accounts with every date moved by the same number of days (400 to 2,400), written back in the same format and the same digits. The Reckoner recomputes the gold answer, so it stays exact. A model that reads copies the new dates; one that leans on patterns from training drifts. 15 accounts per language, fixed.""")
code("""SHIFT_B64 = """ + json.dumps(SHIFT_B64) + """
shifted = [json.loads(l) for l in gzip.decompress(base64.b64decode(SHIFT_B64)).decode("utf-8").splitlines()]
by_l = defaultdict(list)
for x in shifted:
    by_l[x["lang"]].append(x)
sub = [x for lang in sorted(by_l) for x in sorted(by_l[lang], key=lambda x: x["id"])[:15]]
pos = {r["id"]: i for i, r in enumerate(rows)}
meta = {}
for name, repo in ({"Qwen3.5-4B base (untrained)": None, **ADAPTERS} if RUN_METAMORPHIC else {}).items():
    m = base if repo is None else PeftModel.from_pretrained(base, repo)
    m.eval()
    stories = {k: x["story"] for k, x in enumerate(sub)}
    outs = gen_stories(m, list(stories), stories)
    before = sum(score_reader(raw[name][pos[x["id"][:-1]]], rows[pos[x["id"][:-1]]]["case"], rows[pos[x["id"][:-1]]]["label"])["last_day"] for x in sub)
    after = sum(score_reader(outs[k], x["case"], x["label"])["last_day"] for k, x in enumerate(sub))
    meta[name] = {"original_dates_%": round(100 * before / len(sub), 1), "shifted_dates_%": round(100 * after / len(sub), 1), "n": len(sub)}
    print(f"{name:30s} exact last day on {len(sub)} accounts: original dates {meta[name]['original_dates_%']}%  ->  every date shifted {meta[name]['shifted_dates_%']}%")
    if repo is not None:
        base = m.unload()
results["metamorphic_date_shift"] = meta""")
code("""# Real court cases: 8 client accounts written from the facts of reported judgments (Supreme Court and Delhi High Court).
# Gold = what the court decided. The model reads the account, the Reckoner computes, and we compare with the court.
REAL = json.loads(""" + json.dumps(json.dumps([{k: c[k] for k in ("id", "name", "court", "decided", "cite", "source", "account", "court_verdict", "court_last_day")} for c in REAL], ensure_ascii=False), ensure_ascii=False) + """)
from reckoner import reckon
real_results = {}
models = {"Qwen3.5-4B base (untrained)": None, **ADAPTERS}
for name, repo in models.items():
    m = base if repo is None else PeftModel.from_pretrained(base, repo)
    m.eval()
    rows_bak = rows
    texts = []
    for c in REAL:
        enc = tok([chat(prompt_of(c["account"]))], return_tensors="pt").to(m.device)
        with torch.no_grad():
            g = m.generate(**enc, max_new_tokens=MAX_NEW, do_sample=False, pad_token_id=tok.pad_token_id)
        texts.append(tok.decode(g[0, enc["input_ids"].shape[1]:], skip_special_tokens=True))
    hits, asks = [], []
    for c, t in zip(REAL, texts):
        o = parse_json(t)
        try:
            rk = reckon(o).to_dict() if o else {"status": "invalid"}
        except Exception:
            rk = {"status": "invalid"}
        ok = rk.get("verdict") == c["court_verdict"]
        guarded = o is not None and check(o, c["account"])["ok"]
        hits.append(ok); asks.append(not guarded)
        print(f"  {name[:28]:28s} {c['id']} {c['name'][:40]:40s} court {c['court_verdict']:7s} model+Reckoner {str(rk.get('verdict')):7s} {'agrees' if ok else 'DIFFERS'}{'' if guarded else '  (guard: asks to confirm)'}")
    real_results[name] = {"agree": sum(hits), "n": len(hits), "guard_asks": sum(asks),
                          "wrong_and_not_caught": sum(1 for h, a in zip(hits, asks) if not h and not a), "outputs": texts}
    print(f"{name}: agrees with the court in {sum(hits)} of {len(hits)} real cases\\n")
    if repo is not None:
        base = m.unload()
results["real_cases"] = {k: {x: v[x] for x in ("agree", "n", "guard_asks", "wrong_and_not_caught")} for k, v in real_results.items()}""")
code("""import matplotlib.pyplot as plt
names = [b[0] for b in board][::-1]; vals = [b[1] for b in board][::-1]
colors = ["#f47230" if "PARISIMA" in n else ("#9c9c9c" if "base" in n else "#257de0") for n in names]
fig, ax = plt.subplots(figsize=(10, 6.5))
ax.barh(names, vals, color=colors, edgecolor="white", linewidth=2)
for i, v in enumerate(vals):
    ax.text(v + 1, i, f"{v:.1f}%", va="center")
ax.set_xlim(0, 100); ax.set_xlabel("Exact last day correct (%)")
ax.set_title("PARISIMA 4B vs 9 large hosted models, 299 cases in 7 languages")
for s in ["top", "right"]: ax.spines[s].set_visible(False)
plt.tight_layout(); plt.savefig("headtohead.png", dpi=150); plt.show()

json.dump({"results": results, "baseline": BASELINE}, open("headtohead_results.json", "w"), indent=2)
with open("headtohead_outputs.jsonl", "w", encoding="utf-8") as f:
    for i, r in enumerate(rows):
        f.write(json.dumps({"id": r["id"], "lang": r["lang"], **{k: v[i] for k, v in raw.items()}}, ensure_ascii=False) + "\\n")
print("saved headtohead_results.json, headtohead_outputs.jsonl, headtohead.png")""")

nb = {"cells": cells, "metadata": {"kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
      "language_info": {"name": "python"}, "kaggle": {"accelerator": "nvidiaTeslaT4", "isGpuEnabled": True, "isInternetEnabled": True}},
      "nbformat": 4, "nbformat_minor": 5}
out = ROOT / "eval/parisima_headtohead_kaggle.ipynb"
json.dump(nb, open(out, "w"), indent=1, ensure_ascii=False)
print("wrote", out, round(out.stat().st_size / 1024), "KB;", len(rows), "cases")
