// PARISIMA core in JavaScript: Reckoner, gold case generator, story facts, scoring.
// Mirrors reckoner.py / gen_cases.py / prompts.py so the whole pipeline can run in the browser.
(function (root) {
  const DAY = 86400000;
  const iso2d = (s) => (s ? Math.round(Date.parse(s + "T00:00:00Z") / DAY) : null);
  const d2iso = (d) => new Date(d * DAY).toISOString().slice(0, 10);
  const ymd = (d) => { const t = new Date(d * DAY); return [t.getUTCFullYear(), t.getUTCMonth() + 1, t.getUTCDate()]; };
  const mk = (y, m, dd) => Math.round(Date.UTC(y, m - 1, dd) / DAY);
  const dim = (y, m) => new Date(Date.UTC(y, m, 0)).getUTCDate();
  const addPeriod = (d, unit, n) => { if (unit === "d") return d + n; const [y, m, dd] = ymd(d); return mk(y + n, m, Math.min(dd, dim(y + n, m))); };
  const dmy = (d) => { const [y, m, dd] = ymd(d); return String(dd).padStart(2, "0") + "." + String(m).padStart(2, "0") + "." + y; };
  const isSunday = (d) => new Date(d * DAY).getUTCDay() === 0;
  const isSaturday = (d) => new Date(d * DAY).getUTCDay() === 6;

  const ARTICLES = {
    "14": ["y", 3, ["goods_delivered"], "suit"], "15": ["y", 3, ["credit_period_expired"], "suit"],
    "18": ["y", 3, ["work_done"], "suit"], "19": ["y", 3, ["loan_made"], "suit"], "21": ["y", 3, ["loan_made"], "suit"],
    "22": ["y", 3, ["demand_made"], "suit"], "52": ["y", 3, ["rent_became_due"], "suit"],
    "54": ["y", 3, ["date_fixed_for_performance", "refusal_noticed"], "suit"], "55": ["y", 3, ["contract_broken"], "suit"],
    "59": ["y", 3, ["facts_first_known"], "suit"], "65": ["y", 12, ["possession_became_adverse"], "suit"],
    "113": ["y", 3, ["right_to_sue_accrued"], "suit"], "116(a)": ["d", 90, ["decree_date"], "appeal"],
    "116(b)": ["d", 30, ["decree_date"], "appeal"], "123": ["d", 30, ["decree_date", "knowledge_of_decree"], "application"],
    "137": ["y", 3, ["right_to_apply_accrued"], "application"],
  };
  const DEBT = new Set(["14", "15", "18", "19", "21", "22", "52", "113"]);
  const RESTARTS = { acknowledgment_signed: "s.18", part_payment_with_written_record: "s.19" };
  const IGNORED = {
    acknowledgment_unsigned_or_oral: "s.18 needs a written, signed acknowledgment",
    part_payment_without_written_record: "s.19 needs the payment recorded in the payer's writing",
  };
  const EVENT_TYPES = new Set([...Object.keys(RESTARTS), ...Object.keys(IGNORED), "prior_proceeding_wrong_court", "certified_copy_applied", "legal_disability"]);
  const CFROM = mk(2020, 3, 15), CTO = mk(2022, 2, 28), CFLOOR = mk(2022, 3, 1) + 89;

  function reckon(c) {
    const r = { status: "decided", last_day: null, verdict: null, margin_days: null, reasons: [], questions: [], flags: [] };
    const flag = (f) => { if (!r.flags.includes(f)) r.flags.push(f); };
    const art = String(c.article == null ? "" : c.article).trim();
    if (!ARTICLES[art]) { r.status = "invalid"; r.reasons.push("article outside scope"); return r; }
    const [unit, n, triggers, proc] = ARTICLES[art];
    const se = c.start_event || {};
    if (!triggers.includes(se.type)) { r.status = "invalid"; r.reasons.push("trigger does not fit article"); return r; }
    const covid = (start, end) => {
      if (end < CFROM || start > CTO) return end;
      flag("covid");
      if (start >= CFROM) return null;
      const balance = end - CFROM + 1;
      return Math.max(CTO + balance, CFLOOR);
    };
    const pend = (start, u, k) => { const end = addPeriod(start, u, k); const a = covid(start, end); return a === null ? Math.max(addPeriod(CTO, u, k), CFLOOR) : a; };
    const start = iso2d(se.date);
    if (start === null) { r.status = "ask"; r.questions.push("date of " + se.type); }
    const events = (c.events || []).slice().sort((a, b) => String(a.date || "9999").localeCompare(String(b.date || "9999")));
    for (const e of events) {
      if (!EVENT_TYPES.has(e.type)) { r.status = "invalid"; r.reasons.push("unknown event"); return r; }
      if (e.date == null) { r.status = "ask"; r.questions.push("date of " + e.type); }
      if (["prior_proceeding_wrong_court", "certified_copy_applied", "legal_disability"].includes(e.type) && e.end_date == null && e.date != null) { r.status = "ask"; r.questions.push("end of " + e.type); }
    }
    if (r.status === "ask") return r;
    let end = pend(start, unit, n);
    for (const e of events) {
      const d = iso2d(e.date), t = e.type;
      if (IGNORED[t]) continue;
      if (RESTARTS[t]) {
        if (proc !== "suit") continue;
        if (t === "part_payment_with_written_record" && !DEBT.has(art)) continue;
        if (d <= end) { end = pend(d, unit, n); r.reasons.push(dmy(d) + " restart"); }
        continue;
      }
      const ed = iso2d(e.end_date);
      if (t === "prior_proceeding_wrong_court") { if (proc === "appeal" || d > end) continue; end += ed - d + 1; }
      else if (t === "certified_copy_applied") { if (proc !== "appeal" || d > end) continue; end += ed - d + 1; }
      else if (t === "legal_disability") { if (d > start) continue; const alt = pend(ed, unit, unit === "y" ? Math.min(n, 3) : n); if (alt > end) end = alt; }
    }
    let moved = end; while (isSunday(moved)) moved += 1;
    if (isSaturday(moved)) flag("saturday_last_day");
    r.last_day = d2iso(moved);
    const filing = iso2d(c.filing_date), asof = iso2d(c.as_of_date);
    if (filing !== null) { r.margin_days = moved - filing; r.verdict = filing <= moved ? "in_time" : "late"; }
    else if (asof !== null) { r.margin_days = moved - asof; r.verdict = asof <= moved ? "open" : "expired"; }
    if (r.margin_days !== null && Math.abs(r.margin_days) <= 7) flag("near_boundary");
    return r;
  }

  // ---------- generator ----------
  function rng32(seed) { let a = seed >>> 0; return () => { a = (a + 0x6D2B79F5) >>> 0; let t = a; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
  const LANGS = [["en", 0.40], ["hi", 0.12], ["kn", 0.10], ["ta", 0.10], ["te", 0.10], ["mr", 0.09], ["bn", 0.09]];
  const SCENES = {
    "14": "a supplier sold and delivered goods with no credit period agreed; the buyer never paid",
    "15": "goods were sold on a fixed credit period (for example 60 or 90 days); the buyer did not pay when it ended",
    "18": "a contractor or professional finished work at the client's request with no payment date fixed; the client did not pay",
    "19": "a friend or relative lent money with no date fixed for repayment; it was never returned",
    "21": "money was lent under a written note saying it is payable on demand",
    "22": "money was deposited with a person or a cooperative society, repayable on demand; a demand was later made and refused",
    "52": "a landlord is owed arrears of rent for a shop or house",
    "54": "a buyer paid an advance under an agreement to sell a flat or plot; the seller did not complete the sale",
    "55": "a written contract (supply, service or construction) was broken and the other side suffered loss",
    "59": "a person learned that a sale deed or gift deed over their property was obtained by fraud and wants it cancelled",
    "65": "the owner of land or a house finds someone occupying it, claiming it openly against the owner",
    "113": "a loan with a FIXED repayment date was not repaid on that date",
    "116(a)": "a party lost a civil suit decided by a district judge and wants to file a first appeal in the High Court",
    "116(b)": "a party lost a civil suit decided by a civil judge (junior division) and wants to appeal to the district court",
    "123": "a party learns that an ex parte decree was passed against them and wants it set aside",
    "137": "a party wants to apply to court for appointment of an arbitrator after the other side failed to appoint one",
  };
  const CLAIMS = { "14": "unpaid price of goods delivered", "15": "unpaid price of goods sold on credit", "18": "unpaid charges for work done",
    "19": "recovery of money lent", "21": "recovery of loan payable on demand", "22": "return of money deposited", "52": "arrears of rent",
    "54": "specific performance of agreement to sell", "55": "compensation for breach of contract", "59": "cancellation of sale deed",
    "65": "possession of property on title", "113": "recovery of loan with fixed repayment date", "116(a)": "first appeal to High Court",
    "116(b)": "first appeal to district court", "123": "setting aside ex parte decree", "137": "application to appoint arbitrator" };
  const FIRST = ["Ravi", "Lakshmi", "Imran", "Priya", "Suresh", "Kavita", "Arjun", "Meena", "Joseph", "Farhan", "Deepa", "Gurpreet", "Anand", "Shalini", "Vikram", "Nandini", "Kiran", "Rohit", "Fatima", "Sanjay", "Asha", "Manoj", "Bhavna", "Prakash", "Harish", "Sunita", "Rahul", "Ayesha", "Gopal", "Rekha", "Naveen", "Tenzin", "Lalit"];
  const LAST = ["Iyer", "Kulkarni", "Shaikh", "Reddy", "Banerjee", "Patil", "Nair", "Gowda", "Sharma", "Singh", "Das", "Pillai", "Mehta", "Rao", "Chatterjee", "Khan", "Deshmukh", "Menon", "Yadav", "Joshi", "Naidu", "Bose"];
  const TOWNS = ["Hubballi", "Madurai", "Nagpur", "Guntur", "Siliguri", "Kozhikode", "Indore", "Mysuru", "Nashik", "Warangal", "Durgapur", "Tirunelveli", "Belagavi", "Aurangabad", "Vijayawada", "Bhopal", "Mangaluru"];
  const FIRM = ["Traders", "Enterprises", "Builders", "Textiles", "Agencies", "Electricals", "Steels", "Foods"];
  const MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"];
  const TODAY = mk(2026, 12, 11);

  function fmtDate(d, R, lang) {
    const [y, m, dd] = ymd(d); const p2 = (x) => String(x).padStart(2, "0");
    if (lang !== "en") { const s = ["/", ".", "-"][Math.floor(R() * 3)]; return p2(dd) + s + p2(m) + s + y; }
    const suf = dd >= 11 && dd <= 13 ? "th" : ({ 1: "st", 2: "nd", 3: "rd" })[dd % 10] || "th";
    const f = Math.floor(R() * 6);
    return [`${dd} ${MONTHS[m - 1]} ${y}`, `${p2(dd)}/${p2(m)}/${y}`, `${MONTHS[m - 1]} ${dd}, ${y}`, `${dd}${suf} of ${MONTHS[m - 1]} ${y}`, `${p2(dd)}.${p2(m)}.${y}`, `${dd}${suf} ${MONTHS[m - 1]} ${y}`][f];
  }
  const pick = (R, arr) => arr[Math.floor(R() * arr.length)];
  const randInt = (R, lo, hi) => lo + Math.floor(R() * (hi - lo + 1));
  const randDate = (R, lo, hi) => lo + randInt(R, 0, Math.max(0, hi - lo));

  function sample(R, i) {
    for (;;) {
      const art = pick(R, Object.keys(ARTICLES)); const [unit, n, triggers, proc] = ARTICLES[art];
      const trig = pick(R, triggers.slice().sort());
      const cov = R() < 0.15; let lo, hi;
      if (cov) [lo, hi] = unit === "y" ? [mk(2017, 6, 1), mk(2021, 12, 31)] : [mk(2019, 12, 1), mk(2022, 1, 31)];
      else if (unit === "y" && n === 12) [lo, hi] = [mk(2010, 1, 1), mk(2022, 12, 31)];
      else if (unit === "y") [lo, hi] = R() < 0.5 ? [mk(2012, 1, 1), mk(2017, 2, 28)] : [mk(2022, 3, 1), mk(2025, 6, 30)];
      else [lo, hi] = R() < 0.5 ? [mk(2016, 1, 1), mk(2019, 12, 31)] : [mk(2022, 3, 1), mk(2026, 9, 30)];
      const start = randDate(R, lo, hi);
      if (start >= TODAY) continue;
      const c = { proceeding: proc, article: art, claim: CLAIMS[art], start_event: { type: trig, date: d2iso(start) }, events: [], filing_date: null, as_of_date: null, missing_facts: [] };
      const baseEnd = iso2d(reckon(Object.assign({}, c, { as_of_date: d2iso(start) })).last_day);
      const roll = R(); const debt = DEBT.has(art); let ev = null;
      if (proc === "suit" && (debt || art === "54" || art === "65" || roll >= 0.30)) {
        if (roll < 0.20) { const k = pick(R, ["early", "near", "late"]);
          const d = k === "early" ? start + randInt(R, 60, 600) : k === "near" ? baseEnd - randInt(R, 1, 30) : baseEnd + randInt(R, 1, 150);
          ev = { type: "acknowledgment_signed", date: d, end_date: null, note: "signed letter admitting the claim" }; }
        else if (roll < 0.30) ev = { type: "acknowledgment_unsigned_or_oral", date: randDate(R, start + 30, baseEnd), end_date: null, note: "promised on phone to pay" };
        else if (roll < 0.40 && debt) ev = { type: "part_payment_with_written_record", date: R() < 0.5 ? start + randInt(R, 60, 700) : baseEnd - randInt(R, 1, 40), end_date: null, note: "part payment with signed receipt" };
        else if (roll < 0.45 && debt) ev = { type: "part_payment_without_written_record", date: randDate(R, start + 30, baseEnd), end_date: null, note: "cash part payment, nothing in writing" };
        else if (roll >= 0.45 && roll < 0.50) { const d = randDate(R, start + 60, baseEnd - 10); ev = { type: "prior_proceeding_wrong_court", date: d, end_date: d + randInt(R, 60, 500), note: "case returned for want of jurisdiction" }; }
        else if (roll >= 0.50 && roll < 0.53) ev = { type: "legal_disability", date: start, end_date: start + randInt(R, 200, 2000), note: "plaintiff was a minor" };
      } else if (proc === "appeal" && roll < 0.45) { const d = start + randInt(R, 1, 20); ev = { type: "certified_copy_applied", date: d, end_date: d + randInt(R, 5, 60), note: "applied for certified copy of decree" }; }
      if (ev) c.events = [{ type: ev.type, date: d2iso(ev.date), end_date: ev.end_date == null ? null : d2iso(ev.end_date), note: ev.note }];
      const L = iso2d(reckon(Object.assign({}, c, { as_of_date: d2iso(start) })).last_day);
      const latest = Math.max(start, ...c.events.map(e => iso2d(e.end_date || e.date)));
      if (latest >= TODAY) continue;
      const span = unit === "d" ? 30 : 400;
      let target = R() < 0.34 ? L + randInt(R, -7, 7) : L + randInt(R, -span, span);
      target = Math.min(Math.max(target, latest + randInt(R, 1, 20)), TODAY);
      let asof;
      if (R() < 0.6) { c.filing_date = d2iso(target); asof = Math.min(target + randInt(R, 0, 60), TODAY); }
      else asof = Math.max(Math.min(target, TODAY), latest + 1);
      if (asof > TODAY) continue;
      c.as_of_date = d2iso(asof);
      if (R() < 0.10) { c.start_event.date = null; c.missing_facts = ["exact date: " + trig.split("_").join(" ")]; }
      let x = R(), lang = "en"; for (const [l, w] of LANGS) { if (x < w) { lang = l; break; } x -= w; }
      const people = [pick(R, FIRST) + " " + pick(R, LAST), pick(R, FIRST) + " " + pick(R, LAST)];
      const firm = pick(R, LAST) + " " + pick(R, FIRM);
      const amount = pick(R, [45000, 120000, 275000, 650000, 1240000, 3800000, 85000]);
      const ds = {};
      const put = (k, v) => { if (v) ds[k] = fmtDate(iso2d(v), R, lang); };
      put("start", c.start_event.date);
      for (const e of c.events) { put("event_" + e.type, e.date); if (e.end_date) put("event_" + e.type + "_end", e.end_date); }
      put("filing", c.filing_date); put("as_of", c.as_of_date);
      return { id: "pj" + String(i).padStart(5, "0"), lang, scene: SCENES[art], people, firm, town: pick(R, TOWNS), amount_inr: amount, date_strings: ds, case: c, label: reckon(c) };
    }
  }

  // ---------- story facts ----------
  const TRIGGER_TEXT = { goods_delivered: "the goods were delivered", credit_period_expired: "the agreed credit period ended", work_done: "the work was completed",
    loan_made: "the money was handed over as a loan", demand_made: "the depositor demanded the money back", rent_became_due: "the unpaid rent fell due",
    date_fixed_for_performance: "the date fixed in the agreement for completing the sale", refusal_noticed: "the buyer learned the seller was refusing to complete the sale",
    contract_broken: "the other side broke the contract", facts_first_known: "the person first learned of the fraud",
    possession_became_adverse: "the occupant started holding the property openly against the owner",
    right_to_sue_accrued: "the fixed repayment date passed without payment", decree_date: "the court passed the decree",
    knowledge_of_decree: "the person first came to know of the decree", right_to_apply_accrued: "the right to apply arose (the other side failed to act after notice)" };
  const EVENT_TEXT = { acknowledgment_signed: "the other side signed a letter or document admitting the claim",
    acknowledgment_unsigned_or_oral: "the other side only promised by phone or an unsigned message",
    part_payment_with_written_record: "the other side paid part of the amount and gave a signed receipt or note",
    part_payment_without_written_record: "the other side paid part of the amount in cash with nothing in writing",
    prior_proceeding_wrong_court: "the person first filed the case in a court that could not hear it",
    certified_copy_applied: "the person applied for a certified copy of the decree", legal_disability: "the person was a minor when this began" };
  const END_TEXT = { prior_proceeding_wrong_court: "that court returned the case for want of jurisdiction", certified_copy_applied: "the certified copy was ready", legal_disability: "the person turned 18" };
  const inr = (n) => { const s = String(n); if (s.length <= 3) return s; let head = s.slice(0, -3); const tail = s.slice(-3); const parts = []; while (head.length > 2) { parts.unshift(head.slice(-2)); head = head.slice(0, -2); } if (head) parts.unshift(head); return parts.join(",") + "," + tail; };
  function facts(row) {
    const c = row.case, ds = row.date_strings, se = c.start_event;
    const L = [`SITUATION: ${row.scene}.`, `PEOPLE: the client is ${row.people[0]}; the other side is ${row.people[1]} (${row.firm}).`, `TOWN: ${row.town}. AMOUNT: Rs ${inr(row.amount_inr)}.`];
    if (c.article === "116(a)") L.push("COURT: the appeal is to be filed in the High Court.");
    if (c.article === "116(b)") L.push("COURT: the appeal is to be filed in the District Court.");
    L.push("DATES:");
    L.push(se.date ? `- ${ds.start}: ${TRIGGER_TEXT[se.type]}.` : `- date NOT KNOWN: ${TRIGGER_TEXT[se.type]} (the client cannot remember when).`);
    for (const e of c.events) { L.push(`- ${ds["event_" + e.type]}: ${EVENT_TEXT[e.type]}.`); if (e.end_date) L.push(`- ${ds["event_" + e.type + "_end"]}: ${END_TEXT[e.type]}.`); }
    L.push(c.filing_date ? `- ${ds.filing}: the client filed the case, appeal or application.` : "- Nothing has been filed yet.");
    L.push(`- ${ds.as_of}: the day the client is telling this.`);
    return L.join("\n");
  }

  // ---------- scoring ----------
  function parseJSON(text) {
    if (!text) return null; let t = text.trim().replace(/^```(?:json)?\s*/i, "").replace(/\s*```$/, "");
    const a = t.indexOf("{"), b = t.lastIndexOf("}"); if (a < 0 || b < a) return null;
    try { return JSON.parse(t.slice(a, b + 1)); } catch (e) { return null; }
  }
  function score(kind, text, row) {
    const g = row.label, gc = row.case, o = parseJSON(text);
    const s = { parsed: !!o, article: false, verdict: false, last_day: false };
    if (!o) return s;
    if (kind === "direct") {
      s.article = String(o.article || "").replace(/\s/g, "").toLowerCase() === gc.article.toLowerCase();
      const v = String(o.verdict || "").toLowerCase();
      s.verdict = g.status === "ask" ? v === "ask" : v === g.verdict;
      s.last_day = g.status === "ask" ? v === "ask" : o.last_day === g.last_day;
    } else {
      s.article = String(o.article || "").replace(/\s/g, "").toLowerCase() === gc.article.toLowerCase();
      let rk; try { rk = reckon(o); } catch (e) { rk = { status: "invalid" }; }
      s.verdict = g.status === "ask" ? rk.status === "ask" : rk.status === "decided" && rk.verdict === g.verdict;
      s.last_day = g.status === "ask" ? rk.status === "ask" : rk.last_day === g.last_day;
      s.start_date = (o.start_event || {}).date === gc.start_event.date;
    }
    return s;
  }

  root.PARISIMA = { reckon, sample, facts, score, parseJSON, rng32, d2iso, iso2d, ARTICLES };
})(typeof window !== "undefined" ? window : globalThis);
