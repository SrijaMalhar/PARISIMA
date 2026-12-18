"""Verify the headline numbers: rescore every saved answer file with the repository's own scorer and check that the
result is the number the README states. No model, no GPU, no network; about a minute on a laptop CPU.

    python tools/verify_numbers.py

Each line prints the claim, the number recomputed from the raw answers, and OK or MISMATCH. Exit code 1 on any
mismatch. Numbers that need a model to run again (the Hard set and the T4 timing) are not rescored here; their answers
are in results/candidates and results/gguf.
"""
import json, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT), str(ROOT / "eval")]
from score_candidates import bench, mcnemar  # noqa: E402
from real_judgments_score import score as score_real  # noqa: E402

load = lambda p: [json.loads(l) for l in open(p, encoding="utf-8") if l.strip()]
answers = lambda p: json.loads(Path(p).read_text(encoding="utf-8"))
README = (ROOT / "README.md").read_text(encoding="utf-8")
results, failures = [], 0


def claim(text, got, want, in_readme=None):
    global failures
    ok = got == want and (in_readme is None or in_readme in README)
    failures += not ok
    note = "" if in_readme is None or in_readme in README else f"  (README does not contain: {in_readme!r})"
    print(f"{'OK      ' if ok else 'MISMATCH'}  {text}: recomputed {got}, stated {want}{note}")


test = load(ROOT / "data/test_299.jsonl")
gold = {g["id"]: g for g in load(ROOT / "data/gold_cases_3000.jsonl")}
real = load(ROOT / "data/real_accounts.jsonl")

# 1. The released reader, full precision, on all 299 held-out accounts
rel, rel_hits = bench(test, gold, answers(ROOT / "results/candidates/answers_parisima-1927_bench299.json"))
claim("Released reader, exact last day on 299", rel["exact"], 298, "99.7%")
claim("Released reader, dangerous errors on 299", rel["dangerous"], 0, "0 dangerous errors")

# 2. The 4-bit GGUF on a CPU, all 299, and what the guard let through
q4, q4_hits = bench(test, gold, answers(ROOT / "results/gguf/answers_parisima-1927-q4_bench299.json"))
claim("4-bit GGUF on CPU, exact last day on 299", q4["exact"], 286, "286 of all 299")
claim("4-bit GGUF, deadlines the guard let through", q4["guard_given"], 245, "245 deadlines")
claim("4-bit GGUF, of those, right", q4["guard_right"], 245, "all 245 were right")

# 3. The fair baseline: the untrained base told the rules with worked examples
fair, fair_hits = bench(test, gold, answers(ROOT / "results/gguf/answers_base-4b-fair_bench299.json"))
claim("Untrained base told the rules, exact last day %", fair["pct"], 38.8, "38.8%")

# 4. Released reader vs the round-2 candidates (McNemar from the paired answers)
for name, b_want, c_want in (("cand2-hard-plus", 1, 15), ("cand2-gated", 0, 29)):
    p = ROOT / f"results/candidates/answers_{name}_bench299.json"
    if p.exists():
        _, hits = bench(test, gold, answers(p))
        b = sum(1 for x, y in zip(hits, rel_hits) if x and not y); c = sum(1 for x, y in zip(hits, rel_hits) if y and not x)
        claim(f"{name} vs released: cases only each got right", (b, c), (b_want, c_want))

# 5. Real judgments: the released reader and the untrained base on the 23 accounts
for name, verdict_want, given_want in (("parisima-1927", 8, 9), ("base-4b", 0, 0)):
    s, _ = score_real(real, answers(ROOT / f"results/real_judgments/answers_{name}.json"))
    claim(f"Real judgments, {name}: verdict agrees with the court", s["verdict"], verdict_want)
    claim(f"Real judgments, {name}: deadlines the guard let through", s.get("guard_passed", s.get("given")), given_want)
claim("Real judgments stated in the README", True, True, "8 of 23")

# 6. The deadline envelope: the README's figures against results/envelope.json
env = json.loads((ROOT / "results/envelope.json").read_text(encoding="utf-8"))
g = env["gold_299"]
rel = env["systems"]["PARISIMA 4B (released, full precision)"]
claim("Envelope: held-out deadlines resting on a contestable benefit", g["with_a_conditional_benefit"], 68, "**68** rest on at least one benefit")
claim("Envelope: of those, the outcome changes", g["outcome_turns_on_it"], 19, "**19** of them the outcome itself changes")
claim("Envelope: median gap in days", g["median_spread_days"], 237.0, "**237 days**")
claim("Envelope: silent risks left by the released reader", rel["silent_risk"], 18, "**18 silent risks**")
claim("Envelope: deadlines the guard lets through on the 299", rel["deadlines"], 259, "259 deadlines the guard")
claim("Envelope: gold last day inside it, real judgments", env["real_judgments"]["gold_last_day_inside_envelope"], 6, "envelope in 6")
cc = env["courts_on_these_conditions"]
claim("Envelope: real judgments that litigated one of these conditions", cc["judgments"], 7, "**7 of the 26 real judgments**")
claim("Envelope: courts that allowed the benefit", cc["benefit_allowed"], 3, "allowed the benefit in 3")
claim("Envelope: courts that refused the benefit", cc["benefit_refused"], 4, "refused it in 4")
claim("Envelope: Ashok Kumar readings disagree",
      sorted(next(c for c in cc["per_case"] if c["id"] == "R22")["verdicts"]), ["in_time", "late"],
      "24.02.2014 to 02.12.2016")
claim("Envelope: properties hold", subprocess.run(["python", "test_envelope.py"], cwd=ROOT, capture_output=True).returncode, 0)

# 6b. The differential audit: the README's figures against results/oracle_diff.json
od = json.loads((ROOT / "results/oracle_diff.json").read_text(encoding="utf-8"))
claim("Audit: gold case files compared", od["compared"], 5098, "**5,098** gold case files")
claim("Audit: the two counts agree", (od["agree"], od["agreement_pct"]), (5027, 98.61), "**5,027 (98.61%)**")
claim("Audit: disagreements", len(od["cases"]), 71, "differ in **71**")
claim("Audit: every cause named", sorted(od["families"]),
      ["excluded twice", "floor applied before the exclusion", "floor not re-applied"])
claim("Audit: the released reader scores the same under either engine",
      (od["invariance"]["PARISIMA 4B (released)"]["reckoner"]["exact"],
       od["invariance"]["PARISIMA 4B (released)"]["oracle"]["exact"]), (298, 298),
      "the released reader 298 of 299 and\n0 dangerous either way")
claim("Audit: differential properties hold",
      subprocess.run(["python", "test_oracle.py"], cwd=ROOT, capture_output=True).returncode, 0)

ec = od["envelope_covers_the_engines_error"]
claim("Audit: cases where the engine gives more time than the Act allows", ec["engine_gives_more_time"], 57,
      "In **all 57** cases where the Reckoner gives more time")
claim("Audit: the envelope's earliest reading covers every one of them",
      (ec["envelope_earliest_on_or_before_the_correct_day"], ec["exactly_the_correct_day"],
       ec["earlier_than_the_correct_day"]), (57, 46, 11), "exactly the same day in 46, earlier in 11")

# 6c. The exhaustive sweep: results/exhaustive.json against the README
ex = json.loads((ROOT / "results/exhaustive.json").read_text(encoding="utf-8"))
claim("Sweep: case files enumerated", ex["cases_enumerated"], 31744, "**31,744 case\nfiles**")
claim("Sweep: all of them decided", ex["cases_decided"], 31744)
claim("Sweep: invariant breaks", sum(ex["invariant_breaks"].values()), 0, "**0 breaks in 190,464 checks**")
claim("Sweep: the two counts differ", ex["disagreements_total"], 3823, "differ in 3,823 (12.0%)")
claim("Sweep: every disagreement attributed", "unexplained" in ex["disagreements"], False)
claim("Sweep: shapes in the bounded domain", ex["coverage"]["shapes_in_the_bounded_domain"], 448, "reaches **448** shapes")
claim("Sweep: shapes the gold reaches", ex["coverage"]["shapes_in_the_gold"], 186, "gold case files reach **186**")
claim("Sweep: shapes bench 299 reaches", ex["coverage"]["shapes_in_bench_299"], 90, "299 reaches **90**")
claim("Sweep: shapes no gold file reaches", ex["coverage"]["shapes_the_gold_never_reaches"], 262, "**262 of 448 shapes appear in no gold")
claim("Sweep: shapes with five cases or fewer", len(ex["coverage"]["thin_shapes_in_the_gold"]), 75, "75 more are represented by five cases or fewer")

# 6d. AutoScientist's judged win rates, recomputed from the wins, losses and ties the app reports
# (win rate = (wins + ties/2) / rows, the definition in docs/model_size_study.md)
for name, (w, l, ties, want, in_readme) in {
    "1,390-row reader, first release": (59, 13, 52, 68.5, "**68.5%**"),
    "1,927-row reader, released": (83, 25, 74, 65.9, "**65.9%**"),
    "Ablation on Adaptive Data rewrites": (98, 1, 25, 89.1, "89.1%"),
    "1,927 rows on the rewrites, not released": (144, 2, 36, 89.0, "89.0%"),
}.items():
    n = w + l + ties
    claim(f"AutoScientist judged win rate, {name}", round((w + ties / 2) / n * 100, 1), want, in_readme)

# 6e. The error atlas: every failure classified, recomputed from the same saved answers
import subprocess as _sp
_sp.run([sys.executable, "eval/error_atlas.py"], cwd=ROOT, capture_output=True, text=True)
atlas = json.loads((ROOT / "results/error_atlas.json").read_text(encoding="utf-8"))
by_set = {s["set"].split(",")[0] + ("|hard" if "Hard" in s["set"] else ""): s for s in atlas["sets"]}
by_set = {s["set"]: s for s in atlas["sets"]}
bench299 = next(s for s in atlas["sets"] if s["n"] == 299)
real23 = next(s for s in atlas["sets"] if s["n"] == 23)
claim("Atlas: errors on the 299", bench299["errors_total"], 1, "| Total errors | 1 of 299")
claim("Atlas: errors that reached the lawyer on the 299",
      bench299["guard"]["errors_that_reached_the_lawyer"], 0, "**0 of 299 errors reached the lawyer")
claim("Atlas: errors on the 23 real accounts", real23["errors_total"], 19, "19 of 23")
claim("Atlas: of those, reached the lawyer",
      real23["guard"]["errors_that_reached_the_lawyer"], 5, "**5 of those 19 errors reached the lawyer**")
claim("Atlas: wrong article across all three sets", atlas["by_cause_all_sets"]["wrong article"], 36)
claim("Atlas: distractors promoted into legal events", atlas["by_cause_all_sets"]["event invented"], 31)
claim("Atlas: case file correct but last day wrong", atlas["by_cause_all_sets"].get("engine disagreed", 0), 0,
      "In all 96 failures the case file itself is wrong")

# 6f. Per-article: full accuracy on 15 of 16 articles, one miss on Article 54
import subprocess as _sp2
_sp2.run([sys.executable, "eval/per_article.py"], cwd=ROOT, capture_output=True, text=True)
pa = json.loads((ROOT / "results/per_article.json").read_text(encoding="utf-8"))
bench = next(s for s in pa["sets"] if s["total"] == 299)
perfect = sum(1 for r in bench["rows"] if r["exact"] == r["n"])
claim("Per-article: articles with every case exact on the 299", perfect, 15,
      "**15 of the 16 Schedule articles**")
art54 = next(r for r in bench["rows"] if r["article"] == "54")
claim("Per-article: Article 54 is the one miss", (art54["exact"], art54["n"]), (19, 20),
      "**19/20 (95%)**")

# 7. Hosted baseline and guard: the repository's own checkers, run as they are in CI
for cmd, want in ((["python", "eval/hosted_ci.py"], 0), (["python", "eval/guard_eval.py"], 0)):
    r = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True)
    claim(" ".join(cmd) + " exits cleanly", r.returncode, want)

print(f"\n{'All numbers check.' if not failures else f'{failures} mismatch(es).'}")
sys.exit(1 if failures else 0)
