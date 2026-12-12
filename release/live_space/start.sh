#!/bin/sh
# Download the quantized PARISIMA reader once, start llama.cpp's server, then the web app.
# If the model cannot be downloaded, the page still runs: the engine, the guard results and the note work without it.
REPO="${PARISIMA_GGUF_REPO:-Srija9632/parisima-reader-4b-GGUF}"
FILE="${PARISIMA_GGUF_FILE:-parisima-reader-4b-Q4_K_M.gguf}"
MODEL="/tmp/models/$FILE"
mkdir -p /tmp/models
if [ ! -f "$MODEL" ]; then
  python -c "from huggingface_hub import hf_hub_download; hf_hub_download('$REPO', '$FILE', local_dir='/tmp/models')" \
    || echo "Could not download $REPO/$FILE; starting without the model."
fi
if [ -f "$MODEL" ]; then
  /opt/llama.cpp/build/bin/llama-server -m "$MODEL" -c 4096 -t "$(nproc)" -ngl 0 --host 127.0.0.1 --port 8080 --no-webui > /tmp/llama.log 2>&1 &
fi
exec uvicorn app:app --host 0.0.0.0 --port 7860
