"""Tests offline/parisima_offline.py end to end against a stand-in model server that answers with the gold case file.
Checks: the exact training prompt is sent, the answer is parsed, and the Reckoner's verdict and last day match the gold label."""
import json, subprocess, sys, threading
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
rows = [json.loads(l) for l in open(ROOT / "data/test_299.jsonl", encoding="utf-8")]
sys.path.insert(0, str(ROOT / "offline"))
import parisima_offline as P

seen = {}
class H(BaseHTTPRequestHandler):
    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        seen["prompt"] = body.get("prompt")
        reply = {"content": json.dumps(seen["case"], ensure_ascii=False), "timings": {}}
        if self.path == "/api/generate":
            reply = {"response": reply["content"]}
        self.send_response(200); self.send_header("Content-Type", "application/json"); self.end_headers()
        self.wfile.write(json.dumps(reply).encode())
    def log_message(self, *a):
        pass

srv = HTTPServer(("127.0.0.1", 8765), H)
threading.Thread(target=srv.serve_forever, daemon=True).start()
ok = 0
picks = [r for r in rows if r["label"]["status"] != "ask"][:5] + [r for r in rows if r["label"]["status"] == "ask"][:2]
for r in picks:
    seen["case"] = r["case"]
    for backend in ("llama", "ollama"):
        out = subprocess.run([sys.executable, str(ROOT / "offline/parisima_offline.py"), "--text", r["story"], "--backend", backend,
                              "--url", "http://127.0.0.1:8765", "--json"], capture_output=True, text=True)
        res = json.loads(out.stdout)["result"]
        want = r["label"]
        good = res["status"] == "ask" if want["status"] == "ask" else (res["verdict"] == want["verdict"] and res["last_day"] == want["last_day"])
        assert seen["prompt"] == P.chat_prompt(P.prompt_of(r["story"])), "prompt differs from the training prompt"
        assert seen["prompt"].endswith("<|im_start|>assistant\n<think>\n\n</think>\n\n")
        ok += good
# a hallucinated case file must be stopped by the guard
r = picks[0]
bad = json.loads(json.dumps(r["case"])); d = bad["start_event"]["date"]; bad["start_event"]["date"] = d[:-2] + ("%02d" % (int(d[-2:]) % 28 + 1))
seen["case"] = bad
out = subprocess.run([sys.executable, str(ROOT / "offline/parisima_offline.py"), "--text", r["story"], "--url", "http://127.0.0.1:8765", "--json"], capture_output=True, text=True)
assert json.loads(out.stdout)["result"]["status"] == "needs_confirmation", out.stdout[:300]
seen["case"] = r["case"]
note = subprocess.run([sys.executable, str(ROOT / "offline/parisima_offline.py"), "--text", r["story"], "--url", "http://127.0.0.1:8765", "--note"], capture_output=True, text=True).stdout
assert "# Limitation note" in note and "Last day to file" in note
print("guard stops an invented date; --note prints a limitation note")
print(f"offline CLI: {ok}/{2 * len(picks)} runs gave the gold verdict and last day (llama.cpp and Ollama paths)")
assert ok == 2 * len(picks)
srv.shutdown()
