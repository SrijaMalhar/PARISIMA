// The grounding guard in the browser (web/guard.js) must give the same answer as guard.py on every saved case file:
// the 299 gold case files, the real-judgment case files, and every hosted reader answer in the repository.
// Usage: node eval/crosscheck_guard_js_py.js
const fs = require("fs"), path = require("path"), { execFileSync } = require("child_process");
const PE = require(path.join(__dirname, "../web/engine.js"));
const makeGuard = require(path.join(__dirname, "../web/guard.js"));
const out = execFileSync("python3", [path.join(__dirname, "guard_words.py"), "--cases"], { encoding: "utf8", maxBuffer: 1 << 30 }).trim().split("\n");
const PG = makeGuard(JSON.parse(out[0]), PE.reckon);
// The one known wording difference is the engine's, not the guard's: for a case file with no article, reckoner.py
// writes Article 'None' and engine.js writes Article ''. Both reject the case file for the same reason.
const same1 = (p) => p.map((x) => x.replace("Article '' is outside", "Article 'None' is outside"));
let n = 0, same = 0, sameOk = 0, skipped = 0; const diff = [];
for (const line of out.slice(1)) {
  const r = JSON.parse(line);
  if (r.py.error) { skipped++; continue; }
  n++;
  const js = PG.check(r.case, r.story);
  const okSame = js.ok === r.py.ok, all = okSame && JSON.stringify(same1(js.problems)) === JSON.stringify(r.py.problems) && JSON.stringify(js.account_dates) === JSON.stringify(r.py.account_dates);
  if (okSame) sameOk++;
  if (all) same++; else if (diff.length < 5) diff.push({ name: r.name, js: [js.ok, js.problems], py: [r.py.ok, r.py.problems] });
}
console.log(`guard: JavaScript and Python give the same pass or stop on ${sameOk} of ${n} case files, and the same reasons and dates on ${same}`);
if (skipped) console.log(`${skipped} case files make guard.py itself raise, so they are not compared`);
if (diff.length) { console.log("first differences:", JSON.stringify(diff, null, 1)); process.exit(1); }
