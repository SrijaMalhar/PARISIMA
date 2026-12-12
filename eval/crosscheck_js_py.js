// Two independent implementations of the Reckoner (Python and JavaScript) must agree on every case.
// Usage: node eval/crosscheck_js_py.js  (reads data/gold_cases_3000.jsonl and data/real_cases_v1.json)
const fs = require("fs");
global.window = {};
eval(fs.readFileSync(__dirname + "/../pipeline/parisima.js", "utf8"));
const P = global.PARISIMA || window.PARISIMA;
const rows = fs.readFileSync(__dirname + "/../data/gold_cases_3000.jsonl", "utf8").trim().split("\n").map(JSON.parse);
const real = JSON.parse(fs.readFileSync(__dirname + "/../data/real_cases_v1.json", "utf8"));
let same = 0, diff = [];
for (const r of rows) {
  const js = P.reckon(r.case);
  const ok = js.status === r.label.status && (js.last_day || null) === (r.label.last_day || null) && (js.verdict || null) === (r.label.verdict || null);
  if (ok) same++; else if (diff.length < 5) diff.push({ id: r.id, js: [js.status, js.last_day, js.verdict], py: [r.label.status, r.label.last_day, r.label.verdict] });
}
let rsame = 0;
for (const c of real) { const js = P.reckon(c.case); if ((js.last_day || null) === c.reckoner.last_day && (js.verdict || null) === c.reckoner.verdict) rsame++; }
console.log(`gold cases: JavaScript and Python agree on ${same} of ${rows.length}`);
console.log(`real cases: JavaScript and Python agree on ${rsame} of ${real.length}`);
if (diff.length) console.log("first differences:", JSON.stringify(diff));
