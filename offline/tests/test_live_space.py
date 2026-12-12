"""End-to-end test of the live Space app (release/live_space/app.py) without the 4B model.

1. A stand-in llama.cpp server answers with the gold case file: the app must return the gold last day and verdict,
   and the limitation note.
2. The stand-in answers with an invented date: the guard must stop it (no deadline).
3. Optional: a real llama-server (LLAMA_URL, e.g. the tiny test model) checks the app speaks llama.cpp's real API.
4. Optional (PLAYWRIGHT=1): a headless browser uses the live panel on the page like a judge would.
"""
import json, os, subprocess, sys, threading, time, urllib.request
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SPACE = ROOT / "release/live_space"
rows = [json.loads(l) for l in open(ROOT / "data/test_299.jsonl", encoding="utf-8")]
by_story = {r["story"].strip(): r for r in rows}
MODE = {"bad": False}

class Stub(BaseHTTPRequestHandler):
    def do_GET(self):
        self._send({"status": "ok"})
    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        story = body["prompt"].split("Client's account:\n")[1].split("<|im_end|>")[0].strip()
        case = json.loads(json.dumps(by_story[story]["case"]))
        if MODE["bad"] and case["start_event"].get("date"):
            d = case["start_event"]["date"]; case["start_event"]["date"] = d[:-2] + ("%02d" % (int(d[-2:]) % 28 + 1))
        self._send({"content": json.dumps(case, ensure_ascii=False), "timings": {"predicted_per_second": 7.5}})
    def _send(self, o):
        self.send_response(200); self.send_header("Content-Type", "application/json"); self.end_headers(); self.wfile.write(json.dumps(o).encode())
    def log_message(self, *a):
        pass

stub = HTTPServer(("127.0.0.1", 8766), Stub)
threading.Thread(target=stub.serve_forever, daemon=True).start()

def start_app(llama, port):
    p = subprocess.Popen([sys.executable, "-m", "uvicorn", "app:app", "--port", str(port)], cwd=SPACE,
                         env=dict(os.environ, PARISIMA_LLAMA_URL=llama), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    for _ in range(100):
        try:
            urllib.request.urlopen(f"http://127.0.0.1:{port}/api/health", timeout=1); return p
        except Exception:
            time.sleep(0.2)
    raise RuntimeError("app did not start")

def post(port, story):
    req = urllib.request.Request(f"http://127.0.0.1:{port}/api/read", data=json.dumps({"account": story}).encode(), headers={"Content-Type": "application/json"})
    return json.loads(urllib.request.urlopen(req, timeout=600).read())

app = start_app("http://127.0.0.1:8766", 7861)
ok = 0
picks = [r for r in rows if r["label"]["status"] != "ask"][:6] + [r for r in rows if r["label"]["status"] == "ask"][:2]
for r in picks:
    j = post(7861, r["story"])
    lab = r["label"]
    good = (j["result"]["status"] == "ask") if lab["status"] == "ask" else (j["result"]["last_day"] == lab["last_day"] and j["result"]["verdict"] == lab["verdict"])
    assert good and "# Limitation note" in j["note"], j
    ok += 1
print(f"live app with a stand-in model: {ok}/{len(picks)} accounts give the gold result and a limitation note")
MODE["bad"] = True
j = post(7861, picks[0]["story"])
assert j["status"] == "needs_confirmation" and j["result"] is None and "Facts to confirm" in j["note"], j
print("live app: an invented date is stopped by the guard, no deadline given")
MODE["bad"] = False
health = json.loads(urllib.request.urlopen("http://127.0.0.1:7861/api/health").read())
assert health["model_ready"] is True

if os.environ.get("PLAYWRIGHT"):
    import asyncio
    from playwright.async_api import async_playwright
    async def ui():
        async with async_playwright() as p:
            b = await p.chromium.launch(); pg = await b.new_page(viewport={"width": 1280, "height": 1000})
            errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
            await pg.goto("http://127.0.0.1:7861/"); await pg.wait_for_timeout(800)
            assert await pg.is_visible("#live"), "live panel hidden"
            await pg.click("#samples button:nth-child(3)"); await pg.click("#go")
            await pg.wait_for_selector("#liveOut:not([hidden])", timeout=20000)
            big = await pg.text_content("#liveBig"); pill = await pg.text_content("#livePill")
            await pg.screenshot(path=os.environ.get("SHOT", "/tmp/live_panel.png"))
            await b.close()
            assert not errs, errs
            print(f"browser: live panel works (Marathi sample -> '{big}', '{pill}')")
    asyncio.run(ui())
app.terminate()

if os.environ.get("LLAMA_URL"):
    app2 = start_app(os.environ["LLAMA_URL"], 7862)
    j = post(7862, picks[0]["story"])
    print("live app against a real llama-server:", j["status"], "| seconds", j.get("seconds"))
    app2.terminate()
stub.shutdown()
