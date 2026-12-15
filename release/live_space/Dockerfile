# PARISIMA live: the trained 4B reader on a free CPU Space. llama.cpp is pinned to the commit the
# offline pipeline was tested with, and built for any x86-64 CPU (GGML_NATIVE=OFF).
FROM python:3.11-slim
RUN apt-get update && apt-get install -y --no-install-recommends build-essential cmake git ca-certificates && rm -rf /var/lib/apt/lists/*
ARG LLAMA_COMMIT=21c8a8b9c9d374c76a4ed415433e3c287cd5c133
RUN git clone https://github.com/ggml-org/llama.cpp /opt/llama.cpp && cd /opt/llama.cpp && git checkout $LLAMA_COMMIT \
 && cmake -B build -DGGML_NATIVE=OFF -DLLAMA_CURL=OFF -DCMAKE_BUILD_TYPE=Release \
 && cmake --build build --target llama-server -j $(nproc) && rm -rf .git
RUN pip install --no-cache-dir fastapi==0.124.* uvicorn httpx huggingface_hub
RUN useradd -m -u 1000 user
WORKDIR /home/user/app
COPY --chown=user . .
USER user
ENV HF_HOME=/tmp/hf
EXPOSE 7860
CMD ["./start.sh"]
