"""Builds a tiny random model with the exact Qwen3.5 architecture (hybrid linear + full attention, gated q_proj,
vision tower) plus a random LoRA adapter on the same target modules as PARISIMA. Used to test the offline pipeline."""
import json, torch, transformers
from peft import LoraConfig, get_peft_model
torch.manual_seed(0)
real = json.load(open("qwen3_5_4b_config.json"))
tc = dict(real["text_config"])
tc.update(hidden_size=256, intermediate_size=512, num_hidden_layers=4,
          layer_types=["linear_attention"] * 3 + ["full_attention"], head_dim=64, num_attention_heads=4,
          num_key_value_heads=2, linear_key_head_dim=64, linear_value_head_dim=64, linear_num_key_heads=2,
          linear_num_value_heads=4, vocab_size=1024, eos_token_id=2, max_position_embeddings=4096)
tc["rope_parameters"] = dict(tc["rope_parameters"], mrope_section=[3, 3, 2])
vc = dict(real["vision_config"], depth=1, hidden_size=64, intermediate_size=128, num_heads=2, out_hidden_size=256,
          num_position_embeddings=64)
cfg = dict(real, text_config=tc, vision_config=vc, eos_token_id=2, pad_token_id=0, image_token_id=1000,
           video_token_id=1001, vision_start_token_id=1002, vision_end_token_id=1003)
config = transformers.AutoConfig.for_model(**{k: v for k, v in cfg.items() if k not in ("architectures", "transformers_version")})
config.architectures = ["Qwen3_5ForConditionalGeneration"]
model = transformers.Qwen3_5ForConditionalGeneration(config).to(torch.float32)
with torch.no_grad():
    for p in model.parameters():
        p.normal_(0, 0.05)
model.save_pretrained("tiny_base")
keys = list(model.state_dict().keys())
print("params", sum(p.numel() for p in model.parameters()), "| mtp keys:", [k for k in keys if "mtp" in k][:3])
print("sample keys:", [k for k in keys if "layers.3" in k][:12])
print("linear-attn keys:", [k for k in keys if "layers.0." in k][:14])

lc = LoraConfig(r=8, lora_alpha=16, target_modules=["up_proj", "down_proj", "o_proj", "v_proj", "k_proj", "gate_proj", "q_proj"],
                exclude_modules=["model.visual"], task_type="CAUSAL_LM")
pm = get_peft_model(transformers.Qwen3_5ForConditionalGeneration.from_pretrained("tiny_base"), lc)
with torch.no_grad():
    for n, p in pm.named_parameters():
        if "lora_B" in n:
            p.normal_(0, 0.05)
pm.save_pretrained("tiny_adapter")
print("lora modules:", sum(1 for n, _ in pm.named_parameters() if "lora_A" in n))
