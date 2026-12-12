// PARISIMA Reckoner, JavaScript port of reckoner.py with the same reasons, for the browser demo.
// Checked against the Python engine on every gold case by eval/crosscheck_web_engine.js.
const PE = (() => {
  const DAY = 86400000;
  const toD = (s) => (s ? Math.round(Date.parse(s + "T00:00:00Z") / DAY) : null);
  const iso = (d) => new Date(d * DAY).toISOString().slice(0, 10);
  const ymd = (d) => { const t = new Date(d * DAY); return [t.getUTCFullYear(), t.getUTCMonth() + 1, t.getUTCDate()]; };
  const mk = (y, m, dd) => Math.round(Date.UTC(y, m - 1, dd) / DAY);
  const dim = (y, m) => new Date(Date.UTC(y, m, 0)).getUTCDate();
  const dmy = (d) => { const [y, m, dd] = ymd(d); return String(dd).padStart(2, "0") + "." + String(m).padStart(2, "0") + "." + y; };
  const dow = (d) => new Date(d * DAY).getUTCDay();
  const addP = (d, u, n) => { if (u === "d") return d + n; const [y, m, dd] = ymd(d); return mk(y + n, m, Math.min(dd, dim(y + n, m))); };
  const A = {
    "14": ["y", 3, ["goods_delivered"], "suit"], "15": ["y", 3, ["credit_period_expired"], "suit"], "18": ["y", 3, ["work_done"], "suit"],
    "19": ["y", 3, ["loan_made"], "suit"], "21": ["y", 3, ["loan_made"], "suit"], "22": ["y", 3, ["demand_made"], "suit"],
    "52": ["y", 3, ["rent_became_due"], "suit"], "54": ["y", 3, ["date_fixed_for_performance", "refusal_noticed"], "suit"],
    "55": ["y", 3, ["contract_broken"], "suit"], "59": ["y", 3, ["facts_first_known"], "suit"], "65": ["y", 12, ["possession_became_adverse"], "suit"],
    "113": ["y", 3, ["right_to_sue_accrued"], "suit"], "116(a)": ["d", 90, ["decree_date"], "appeal"], "116(b)": ["d", 30, ["decree_date"], "appeal"],
    "123": ["d", 30, ["decree_date", "knowledge_of_decree"], "application"], "137": ["y", 3, ["right_to_apply_accrued"], "application"],
  };
  const RESTARTS = { acknowledgment_signed: "s.18", part_payment_with_written_record: "s.19" };
  const DEBT = new Set(["14", "15", "18", "19", "21", "22", "52", "113"]);
  const IGNORED = { acknowledgment_unsigned_or_oral: "s.18 needs a written, signed acknowledgment",
    part_payment_without_written_record: "s.19 needs the payment recorded in the payer's writing" };
  const SPAN = new Set(["prior_proceeding_wrong_court", "certified_copy_applied", "legal_disability"]);
  const EVT = new Set([...Object.keys(RESTARTS), ...Object.keys(IGNORED), ...SPAN]);
  const CF = mk(2020, 3, 15), CT = mk(2022, 2, 28), CFLOOR = mk(2022, 3, 1) + 89;
  const sp = (t) => t.split("_").join(" ");

  function reckon(c) {
    const r = { status: "decided", last_day: null, verdict: null, margin_days: null, reasons: [], questions: [], flags: [] };
    const flag = (f) => { if (!r.flags.includes(f)) r.flags.push(f); };
    const art = String(c.article == null ? "" : c.article).trim();
    if (!A[art]) { r.status = "invalid"; r.reasons.push(`Article '${art}' is outside the 16 articles PARISIMA covers.`); return r; }
    const [u, n, trig, proc] = A[art];
    const se = c.start_event || {};
    if (!trig.includes(se.type)) { r.status = "invalid"; r.reasons.push(`Trigger '${se.type}' does not start time under Article ${art}.`); return r; }
    const covid = (s, e) => {
      if (e < CF || s > CT) return e;
      flag("covid");
      if (s >= CF) { r.reasons.push("Period began inside 15.03.2020 to 28.02.2022, so it runs only from 01.03.2022."); return null; }
      const bal = e - CF + 1, ne = Math.max(CT + bal, CFLOOR);
      r.reasons.push(`Supreme Court order of 10.01.2022: ${bal} days were left on 15.03.2020; they run again from 01.03.2022 (at least 90 days), so the last day moves to ${dmy(ne)}.`);
      return ne;
    };
    const pend = (s) => { const e = addP(s, u, n); const a = covid(s, e); return a === null ? Math.max(addP(CT, u, n), CFLOOR) : a; };
    const start = toD(se.date);
    if (start === null) { r.status = "ask"; r.questions.push(`On what date did this happen: ${sp(se.type)}?`); }
    for (const q of c.missing_facts || []) if (!r.questions.includes(q)) r.questions.push(q);
    const evs = (c.events || []).slice().sort((a, b) => String(a.date || "9999").localeCompare(String(b.date || "9999")));
    for (const e of evs) {
      if (!EVT.has(e.type)) { r.status = "invalid"; r.reasons.push(`Unknown event type '${e.type}'.`); return r; }
      if (!e.date) { r.status = "ask"; r.questions.push(`On what date was the ${sp(e.type)}?`); }
      if (SPAN.has(e.type) && !e.end_date && e.date) { r.status = "ask"; r.questions.push(`When did the ${sp(e.type)} end?`); }
    }
    if (r.status === "ask") return r;
    let end = pend(start);
    r.reasons.unshift(`Article ${art}: ${n} ${u === "y" ? "years" : "days"} from ${dmy(start)} (${sp(se.type)}), first day excluded under s.12(1).`);
    for (const e of evs) {
      const d = toD(e.date), t = e.type;
      if (IGNORED[t]) { r.reasons.push(`${dmy(d)}: ${sp(t)} does not count (${IGNORED[t]}).`); continue; }
      if (RESTARTS[t]) {
        if (proc !== "suit") { r.reasons.push(`${dmy(d)}: ${RESTARTS[t]} restarts do not apply to this ${proc}.`); continue; }
        if (t === "part_payment_with_written_record" && !DEBT.has(art)) { r.reasons.push(`${dmy(d)}: s.19 applies only to a debt or legacy; this payment does not restart time.`); continue; }
        if (d <= end) { end = pend(d); r.reasons.push(`${dmy(d)}: ${sp(t)} before expiry; ${RESTARTS[t]} starts a fresh period, new last day ${dmy(end)}.`); }
        else r.reasons.push(`${dmy(d)}: ${sp(t)} came after the period had run out on ${dmy(end)}; it cannot revive a barred claim.`);
        continue;
      }
      const ed = toD(e.end_date);
      if (t === "prior_proceeding_wrong_court") {
        if (proc === "appeal") { r.reasons.push("s.14 exclusion is for suits and applications; ignored for this appeal."); continue; }
        if (d > end) { r.reasons.push(`Earlier case filed ${dmy(d)}, after the last day; s.14 cannot help.`); continue; }
        const x = ed - d + 1; end += x;
        r.reasons.push(`${dmy(d)} to ${dmy(ed)} spent in a court without jurisdiction: s.14 excludes ${x} days, last day ${dmy(end)}.`);
      } else if (t === "certified_copy_applied") {
        if (proc !== "appeal") { r.reasons.push("Certified-copy time is excluded only for appeals; ignored."); continue; }
        if (d > end) { r.reasons.push(`Copy applied for on ${dmy(d)}, after the period ran out; no exclusion.`); continue; }
        const x = ed - d + 1; end += x;
        r.reasons.push(`Certified copy applied ${dmy(d)}, ready ${dmy(ed)}: s.12(2) excludes ${x} days, last day ${dmy(end)}.`);
      } else if (t === "legal_disability") {
        if (d > start) { r.reasons.push("Disability began after time started; s.9 says time keeps running."); continue; }
        const e2 = addP(ed, u, u === "y" ? Math.min(n, 3) : n); const a2 = covid(ed, e2);
        const alt = a2 === null ? Math.max(addP(CT, u, u === "y" ? Math.min(n, 3) : n), CFLOOR) : a2;
        if (alt > end) { end = alt; r.reasons.push(`Plaintiff under disability until ${dmy(ed)}; s.6 and s.8 give until ${dmy(end)}.`); }
      }
    }
    let m = end; while (dow(m) === 0) m += 1;
    if (m !== end) r.reasons.push(`${dmy(end)} is a Sunday; s.4 lets it be filed on ${dmy(m)}.`);
    if (dow(m) === 6) flag("saturday_last_day");
    end = m; r.last_day = iso(end);
    const f = toD(c.filing_date), a = toD(c.as_of_date);
    if (f !== null) {
      r.margin_days = end - f;
      if (f <= end) { r.verdict = "in_time"; r.reasons.push(`Filed ${dmy(f)}: in time with ${r.margin_days} days to spare.`); }
      else { r.verdict = "late"; r.reasons.push(`Filed ${dmy(f)}: ${-r.margin_days} days late.`); }
    } else if (a !== null) {
      r.margin_days = end - a; r.verdict = a <= end ? "open" : "expired";
      r.reasons.push(`Not yet filed. As of ${dmy(a)}: ` + (a <= end ? `${r.margin_days} days left.` : `time ran out ${-r.margin_days} days ago.`));
    }
    if (r.verdict === "late" || r.verdict === "expired") {
      if (proc === "suit") r.reasons.push("s.3: a late suit must be dismissed even if no one objects; s.5 condonation is not available for suits.");
      else r.reasons.push(`s.3 bars it, but s.5 lets the court admit a late ${proc} for sufficient cause.`);
    }
    if (r.margin_days !== null && Math.abs(r.margin_days) <= 7) flag("near_boundary");
    return r;
  }
  return { reckon, A, dmy, toD, iso, CF, CT };
})();
if (typeof module !== "undefined") module.exports = PE;
