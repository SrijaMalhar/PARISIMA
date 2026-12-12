// The browser demo's engine must give the same status, last day, verdict and reasons as reckoner.py.
const fs = require("fs");
const PE = require(__dirname + "/../web/engine.js");
const rows = fs.readFileSync(__dirname + "/../data/gold_cases_3000.jsonl", "utf8").trim().split("\n").map(JSON.parse);
const real = JSON.parse(fs.readFileSync(__dirname + "/../data/real_cases_v1.json", "utf8"));
const py = JSON.parse(fs.readFileSync(process.argv[2] || "/tmp/py_out.json", "utf8"));
const cases = rows.map((r) => r.case).concat(real.map((c) => c.case));
let same = 0, sameReasons = 0, firstDiff = null;
cases.forEach((c, i) => {
  const j = PE.reckon(c), p = py[i];
  const ok = j.status === p.status && (j.last_day || null) === (p.last_day || null) && (j.verdict || null) === (p.verdict || null);
  if (ok) same++;
  if (JSON.stringify(j.reasons) === JSON.stringify(p.reasons)) sameReasons++; else if (!firstDiff) firstDiff = { i, js: j.reasons, py: p.reasons };
});
console.log(`status, last day and verdict agree on ${same} of ${cases.length}; reasons word for word on ${sameReasons} of ${cases.length}`);
if (firstDiff) console.log(JSON.stringify(firstDiff, null, 1));
