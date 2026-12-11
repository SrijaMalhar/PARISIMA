
(() => {
const API = "https://api.prod.adaptionlabs.ai/api/v1/responses";
const TPL = { writer: "You write realistic accounts of Indian civil disputes, the way a client would tell them to a lawyer or write to a legal-aid clinic.\nRules:\n- Write in {lang}. 120 to 260 words. First person or third person. Plain, natural, a little disorganised, like a real person.\n- Use the people, firm, town and amount given. Add one or two ordinary details that do not matter legally (family, phone calls, how they met).\n- Every date listed under DATES must appear in the text exactly as written there, character for character. Write no other dates at all (no birthdays, no other years with a day and month).\n- Tell events in the order a person remembers them, not always in time order.\n- If a fact says its date is NOT KNOWN, mention the event vaguely without any date.\n- Never give a legal conclusion. Never use the words time-barred, limitation, Article, Section or Limitation Act (or their {lang} equivalents).\n- Output only the account. No title, no notes.", direct: "You are an expert in the Indian Limitation Act, 1963. Read the client's account. Decide which article of the Schedule applies, compute the last day for filing (apply sections 4, 12, 14, 18, 19, 6 and 8 where relevant, and the Supreme Court order of 10 January 2022 excluding 15.03.2020 to 28.02.2022), and say whether the filing was or is in time.\nAnswer with one JSON object only:\n{\"article\": \"15\", \"last_day\": \"YYYY-MM-DD\" or null, \"verdict\": \"in_time\" | \"late\" | \"open\" | \"expired\" | \"ask\", \"missing\": [\"...\"]}\nUse \"116(a)\" for a first appeal to a High Court and \"116(b)\" for one to a lower court. verdict: in_time/late if a filing date is given; open/expired if nothing is filed yet (judged on the day the client speaks); ask if a date needed for the count is not in the account.", reader: "Read the client's account of an Indian civil dispute and extract a case file. Do not compute any deadline.\nAnswer with one JSON object only, with exactly these keys:\n{\"proceeding\": \"suit\"|\"appeal\"|\"application\", \"article\": \"<Schedule article as a string, e.g. 15, 113, 116(a)>\", \"claim\": \"<max 12 words>\",\n \"start_event\": {\"type\": \"<trigger type>\", \"date\": \"YYYY-MM-DD\" or null},\n \"events\": [{\"type\": \"<event type>\", \"date\": \"YYYY-MM-DD\", \"end_date\": \"YYYY-MM-DD\" or null, \"note\": \"<max 12 words>\"}],\n \"filing_date\": \"YYYY-MM-DD\" or null, \"as_of_date\": \"YYYY-MM-DD\", \"missing_facts\": [\"...\"]}\nTrigger types: goods_delivered, credit_period_expired, work_done, loan_made, demand_made, rent_became_due, date_fixed_for_performance, refusal_noticed, contract_broken, facts_first_known, possession_became_adverse, right_to_sue_accrued, decree_date, knowledge_of_decree, right_to_apply_accrued.\nEvent types: acknowledgment_signed, acknowledgment_unsigned_or_oral, part_payment_with_written_record, part_payment_without_written_record, prior_proceeding_wrong_court, certified_copy_applied, legal_disability.\nDates in the account are day-month-year. If a needed date is not given, use null and name it in missing_facts." };
const LANG = {"en": "English", "hi": "Hindi", "kn": "Kannada", "ta": "Tamil", "te": "Telugu", "mr": "Marathi", "bn": "Bengali"};
const EVAL_MODELS = ["qwen3.5-397b", "deepseek-v4-flash", "glm-5.2", "gemma-4-31b-it"];
const P = window.PAR = window.PAR || { queue: [], inflight: 0, conc: 12, stop: false, running: false,
  stats: { calls: 0, fails: 0, retries: 0, inTok: 0, outTok: 0, reasonTok: 0, cost: 0, byModel: {} }, errs: [] };
P.writerModel = "qwen3.5-397b";
function idb() { return new Promise((res, rej) => { const r = indexedDB.open("parisima", 1);
  r.onupgradeneeded = () => { r.result.createObjectStore("results", { keyPath: "id" }); };
  r.onsuccess = () => res(r.result); r.onerror = () => rej(r.error); }); }
P.put = async (rec) => { const db = await idb(); return new Promise((res, rej) => { const tx = db.transaction("results", "readwrite");
  tx.objectStore("results").put(rec); tx.oncomplete = () => res(); tx.onerror = () => rej(tx.error); }); };
P.all = async () => { const db = await idb(); return new Promise((res, rej) => { const q = db.transaction("results").objectStore("results").getAll();
  q.onsuccess = () => res(q.result); q.onerror = () => rej(q.error); }); };
P.addWriter = (cases) => { for (const c of cases) P.queue.push({ id: c.id + ":writer", kind: "writer", model: P.writerModel, lang: c.lang, input: c.input, case_id: c.id }); };
P.addEval = (case_id, story) => { for (const m of EVAL_MODELS) for (const k of ["direct", "reader"]) P.queue.push({ id: case_id + ":" + k + ":" + m, kind: k, model: m, input: story, case_id }); };
async function call(job) {
  const instructions = job.kind === "writer" ? TPL.writer.split("{lang}").join(LANG[job.lang]) : TPL[job.kind];
  const body = { model: job.model, instructions, input: job.input, max_output_tokens: job.kind === "writer" ? 3000 : 5000,
    temperature: job.kind === "writer" ? 0.9 : 0 };
  for (let a = 0; a < 5 && !P.stop; a++) {
    try {
      const r = await fetch(API, { method: "POST", headers: { "Authorization": "Bearer " + P.key, "Content-Type": "application/json" }, body: JSON.stringify(body) });
      if (r.status === 429 || r.status >= 500) { P.stats.retries++; await new Promise(z => setTimeout(z, 1500 * (a + 1) ** 2)); continue; }
      const j = await r.json();
      if (!r.ok) { P.stats.fails++; P.errs.push(job.id + " " + r.status + " " + JSON.stringify(j).slice(0, 200)); return null; }
      const u = j.usage || {}; const rt = (u.output_tokens_details || {}).reasoning_tokens || 0;
      P.stats.calls++; P.stats.inTok += u.input_tokens || 0; P.stats.outTok += u.output_tokens || 0; P.stats.reasonTok += rt; P.stats.cost += u.cost || 0;
      const bm = P.stats.byModel[job.model] = P.stats.byModel[job.model] || { calls: 0, tok: 0, cost: 0 };
      bm.calls++; bm.tok += u.total_tokens || 0; bm.cost += u.cost || 0;
      const rec = { id: job.id, kind: job.kind, model: job.model, case_id: job.case_id, status: j.status, text: j.output_text || "",
        usage: { in: u.input_tokens, out: u.output_tokens, reason: rt, cost: u.cost }, t: Date.now() };
      await P.put(rec);
      return rec;
    } catch (e) { P.stats.retries++; await new Promise(z => setTimeout(z, 2000 * (a + 1))); }
  }
  P.stats.fails++; P.errs.push(job.id + " gave up"); return null;
}
async function worker() {
  while (!P.stop) {
    const job = P.queue.shift();
    if (!job) { if (P.inflight === 0 && P.queue.length === 0) return; await new Promise(z => setTimeout(z, 1000)); continue; }
    P.inflight++;
    const rec = await call(job);
    P.inflight--;
    if (rec && job.kind === "writer" && rec.text && rec.text.length > 200 && P.autoEval) P.addEval(job.case_id, rec.text);
  }
}
P.start = () => { if (P.running) return "already running"; P.running = true; P.stop = false;
  Promise.all(Array.from({ length: P.conc }, worker)).then(() => { P.running = false; }); return "started " + P.conc; };
P.status = () => ({ running: P.running, queued: P.queue.length, inflight: P.inflight, ...P.stats, byModel: P.stats.byModel, lastErrs: P.errs.slice(-3) });
P.exportGz = async (from, n, kind) => { let all = (await P.all()).sort((a, b) => a.t - b.t); if (kind) all = all.filter(r => r.kind === kind);
  const part = all.slice(from, from + n); const blob = new Blob([JSON.stringify(part)]);
  const gz = await new Response(blob.stream().pipeThrough(new CompressionStream("gzip"))).arrayBuffer();
  let s = ""; const b = new Uint8Array(gz); for (let i = 0; i < b.length; i += 0x8000) s += String.fromCharCode.apply(null, b.subarray(i, i + 0x8000));
  return { total: all.length, count: part.length, b64: btoa(s) }; };
return "runner ready";
})()
