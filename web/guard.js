// PARISIMA grounding guard, JavaScript port of guard.py for the browser demo: G1 to G4, no model involved.
// The month names, High Court words and digit blocks are injected from guard.py at build time (web/build.py),
// so the two lists cannot drift. eval/crosscheck_guard_js_py.js checks this port against guard.py on every
// saved reader answer in the repository.
function makeGuard(W, reckon) {
  const DIG = {};
  W.zeros.forEach((z) => { for (let i = 0; i < 10; i++) DIG[String.fromCodePoint(z + i)] = String(i); });
  const digits = (t) => Array.from(t, (ch) => DIG[ch] || ch).join("");
  const MONTH_OF = {};
  Object.entries(W.months).forEach(([m, names]) => names.forEach((n) => { MONTH_OF[n] = +m; }));
  const esc = (s) => s.replace(/[.*+?^${}()|[\]\\\/-]/g, "\\$&");
  const MONTH_RE = Object.keys(MONTH_OF).sort((a, b) => b.length - a.length).map(esc).join("|");
  const ORD = "(?:st|nd|rd|th|મી|લી|જી|થી|ই|শে|লা|রা|ঠা|वीं|वां|वाँ|ਵੀਂ)?";
  const PATTERNS = [
    ["dmy", new RegExp("(?<!\\d)(\\d{1,2})\\s*[./-]\\s*(\\d{1,2})\\s*[./-]\\s*(\\d{4})(?!\\d)", "g")],
    ["ymd", new RegExp("(?<!\\d)(\\d{4})-(\\d{1,2})-(\\d{1,2})(?!\\d)", "g")],
    ["d_month_y", new RegExp("(?<!\\d)(\\d{1,2})" + ORD + "(?:\\s+of)?[\\s,]*(" + MONTH_RE + ")\\.?[\\s,]*(\\d{4})(?!\\d)", "gi")],
    ["month_d_y", new RegExp("(" + MONTH_RE + ")\\.?\\s+(\\d{1,2})" + ORD + ",?\\s*(\\d{4})(?!\\d)", "gi")],
  ];
  const pad = (n, w) => String(n).padStart(w, "0");
  // a real calendar date, as Python's date() would accept it, or null
  const mkDate = (y, m, d) => {
    if (!(y >= 1 && y <= 9999 && m >= 1 && m <= 12 && d >= 1)) return null;
    const t = new Date(Date.UTC(2000, m - 1, d)); t.setUTCFullYear(y);
    if (t.getUTCMonth() !== m - 1 || t.getUTCDate() !== d) return null;
    return pad(y, 4) + "-" + pad(m, 2) + "-" + pad(d, 2);
  };
  const namesHighCourt = (text) => { const t = String(text || "").toLowerCase(); return W.high.some((k) => t.includes(k)); };
  // every calendar date written in the account: [iso, start, end] spans in the original text
  function spans(text) {
    const raw = String(text || ""), t = digits(raw), out = [];
    // digits() keeps one character per code point, so map code-point offsets back to string offsets
    const cps = Array.from(raw), at = [0]; cps.forEach((c, i) => at.push(at[i] + c.length));
    const tc = Array.from(t), toCp = []; let k = 0; tc.forEach((c, i) => { for (let j = 0; j < c.length; j++) toCp[k + j] = i; k += c.length; }); toCp[k] = tc.length;
    for (const [kind, rx] of PATTERNS) {
      rx.lastIndex = 0; let m;
      while ((m = rx.exec(t))) {
        let d = null;
        if (kind === "dmy") d = mkDate(+m[3], +m[2], +m[1]);
        else if (kind === "ymd") d = mkDate(+m[1], +m[2], +m[3]);
        else if (kind === "d_month_y") { const mo = MONTH_OF[m[2].toLowerCase()]; d = mo ? mkDate(+m[3], mo, +m[1]) : null; }
        else { const mo = MONTH_OF[m[1].toLowerCase()]; d = mo ? mkDate(+m[3], mo, +m[2]) : null; }
        if (d) out.push([d, at[toCp[m.index]], at[toCp[m.index + m[0].length]]]);
      }
    }
    return out;
  }
  const accountDates = (text) => new Set(spans(text).map((s) => s[0]));
  function caseDates(c) {
    const out = [], se = c.start_event || {};
    if (se.date) out.push([`start event (${pyStr(se.type)})`, se.date]);
    for (const e of c.events || []) {
      if (e && e.date) out.push([`event (${pyStr(e.type)})`, e.date]);
      if (e && e.end_date) out.push([`event end (${pyStr(e.type)})`, e.end_date]);
    }
    if (c.filing_date) out.push(["filing date", c.filing_date]);
    if (c.as_of_date) out.push(["today's date", c.as_of_date]);
    return out;
  }
  function pyStr(v) { return v === undefined || v === null ? "None" : v === true ? "True" : v === false ? "False" : String(v); }
  const isoOk = (s) => { const m = /^(\d{4})-(\d{2})-(\d{2})$/.exec(String(s)); return m ? mkDate(+m[1], +m[2], +m[3]) : null; };
  function check(c, account) {
    const problems = [];
    if (!c || typeof c !== "object" || Array.isArray(c)) return { ok: false, problems: ["no readable case file"], account_dates: [] };
    const written = accountDates(account), dates = caseDates(c);
    for (const [label, d] of dates) {                                          // G1
      if (isoOk(d) === null) problems.push(`${label}: '${pyStr(d)}' is not a valid date`);
      else if (!written.has(d)) problems.push(`${label}: ${d} does not appear in the client's account`);
    }
    const parsed = new Map(); dates.forEach(([label, d]) => parsed.set(label, isoOk(d)));
    const today = parsed.get("today's date") || null;
    let start = null; for (const [k, v] of parsed) if (k.startsWith("start event")) { start = v; break; }
    const filing = parsed.get("filing date") || null;
    for (const [label, d] of parsed) if (d && today && d > today && label !== "today's date") problems.push(`${label} ${d} is after today's date ${today}`);  // G2
    if (start && filing && filing < start) problems.push(`filing date ${filing} is before the start event ${start}`);
    for (const [label, d] of parsed) if (d && start && label.startsWith("event (") && d < start) problems.push(`${label} ${d} is before the start event ${start}`);
    const art = ("article" in c ? pyStr(c.article) : "").replace(/ /g, "");     // G4
    if (art === "116(a)" && !namesHighCourt(account))
      problems.push("Article 116(a) is for an appeal to a High Court, but the account does not name the High Court " +
                    "(an appeal to any other court gets 30 days under 116(b))");
    if (art === "116(b)" && namesHighCourt(account)) problems.push("the account names the High Court, so the appeal is under Article 116(a), not 116(b)");
    try {                                                                      // G3
      const rk = reckon(c);
      if (rk.status === "invalid") problems.push(...rk.reasons);
    } catch (e) { problems.push(`the Reckoner could not read the case file (${e && e.name || "Error"})`); }
    return { ok: !problems.length, problems, account_dates: [...written].sort() };
  }
  return { check, spans, accountDates, namesHighCourt };
}
if (typeof module !== "undefined") module.exports = makeGuard;
