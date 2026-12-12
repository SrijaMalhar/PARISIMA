"""PARISIMA live: the trained 4B reader on a CPU, behind the grounding guard and the Reckoner.

POST /api/read {"account": "..."} -> the model's case file, the guard's checks, the Reckoner's result and a
limitation note. The model runs in a local llama.cpp server (llama-server) inside this container; the
account is processed in memory and never stored or logged.
"""
import asyncio, json, os, re, time
from pathlib import Path

import httpx
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse, JSONResponse
from pydantic import BaseModel

from guard import check
from note import limitation_note
from reckoner import reckon

HERE = Path(__file__).resolve().parent
LLAMA = os.environ.get("PARISIMA_LLAMA_URL", "http://127.0.0.1:8080")
MAX_CHARS = int(os.environ.get("PARISIMA_MAX_CHARS", "6000"))
READER = (HERE / "prompts.py").read_text(encoding="utf-8").split('READER_INSTRUCTIONS = """')[1].split('"""')[0]
GATE = asyncio.Semaphore(1)            # one generation at a time on a small CPU; others wait their turn
WAITING = {"n": 0}

app = FastAPI(title="PARISIMA live", docs_url=None, redoc_url=None)


class Account(BaseModel):
    account: str


def chat_prompt(story):
    """Exactly the training prompt, in Qwen3.5's chat format with thinking off."""
    user = READER + "\n\nClient's account:\n" + story.strip()
    return "<|im_start|>user\n" + user + "<|im_end|>\n<|im_start|>assistant\n<think>\n\n</think>\n\n"


def parse_json(text):
    t = re.sub(r"<think>.*?</think>", "", text or "", flags=re.S).strip()
    m = re.search(r"\{.*\}", t, flags=re.S)
    if not m:
        return None
    try:
        o = json.loads(m.group(0))
        return o if isinstance(o, dict) else None
    except ValueError:
        return None


@app.get("/")
def index():
    return FileResponse(HERE / "index.html")


@app.get("/api/health")
async def health():
    try:
        async with httpx.AsyncClient(timeout=3) as c:
            ok = (await c.get(LLAMA + "/health")).json().get("status") == "ok"
    except Exception:
        ok = False
    return {"model_ready": ok, "waiting": WAITING["n"]}


@app.post("/api/read")
async def read(a: Account):
    story = a.account.strip()
    if len(story) < 40:
        raise HTTPException(400, "Please paste a fuller account (at least a few sentences with dates).")
    if len(story) > MAX_CHARS:
        raise HTTPException(400, f"Please keep the account under {MAX_CHARS} characters.")
    WAITING["n"] += 1
    try:
        async with GATE:
            t0 = time.time()
            async with httpx.AsyncClient(timeout=600) as c:
                r = await c.post(LLAMA + "/completion", json={"prompt": chat_prompt(story), "n_predict": 512, "temperature": 0,
                                                              "top_k": 1, "cache_prompt": True, "stop": ["<|im_end|>"]})
            out = r.json()
            seconds = round(time.time() - t0, 1)
    except httpx.HTTPError:
        raise HTTPException(503, "The model is still loading. Try again in a minute.")
    finally:
        WAITING["n"] -= 1
    raw = out.get("content", "")
    case = parse_json(raw)
    if case is None:
        return JSONResponse({"status": "unreadable", "raw": raw[:1500], "seconds": seconds,
                             "message": "The model did not return a readable case file, so nothing was computed."})
    g = check(case, story)
    result = None
    if g["ok"]:
        try:
            result = reckon(case).to_dict()
        except Exception as e:
            result = {"status": "invalid", "reasons": [str(e)]}
    note = limitation_note(case, story)
    t = out.get("timings", {})
    return {"status": "ok" if g["ok"] else "needs_confirmation", "case_file": case, "guard": g, "result": result, "note": note,
            "seconds": seconds, "tokens_per_second": round(t.get("predicted_per_second", 0), 1)}
