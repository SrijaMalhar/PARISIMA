"""Test-only wrapper: runs llama.cpp's real Qwen3.5 converter on the tiny model, replacing only the tokenizer
step with a dummy 1,024-token vocab (the real tokenizer path is standard and covered by official Qwen3.5 GGUFs)."""
import os, sys
LLAMA = os.environ.get("LLAMA_CPP", "llama.cpp")
sys.path.insert(0, LLAMA + "")
sys.path.insert(0, LLAMA + "/gguf-py")
import convert_hf_to_gguf as C
from conversion.base import TextModel

def dummy_vocab(self):
    n = self.hparams.get("vocab_size") or self.hparams["text_config"]["vocab_size"]
    w = self.gguf_writer
    w.add_tokenizer_model("gpt2"); w.add_tokenizer_pre("qwen2")
    w.add_token_list([f"<t{i}>" for i in range(n)]); w.add_token_types([1] * n)
    w.add_token_merges(["< t"]); w.add_eos_token_id(2); w.add_bos_token_id(1); w.add_add_bos_token(False)

TextModel.set_vocab = dummy_vocab
import conversion.qwen as Q
Q.Qwen3_5TextModel.set_vocab = dummy_vocab
C.main()
