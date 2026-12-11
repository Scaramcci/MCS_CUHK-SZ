"""Train a QLoRA adapter or evaluate the three candidate labels by next-token likelihood."""
import argparse
import json
from pathlib import Path

import torch
from peft import LoraConfig, PeftModel, get_peft_model, prepare_model_for_kbit_training
from transformers import AutoModelForCausalLM, AutoTokenizer, BitsAndBytesConfig, set_seed

LABELS = ["negative", "neutral", "positive"]
INSTRUCTION = "Classify this financial news from an investor's perspective. Answer with exactly one label: negative, neutral, or positive."


def main():
    p = argparse.ArgumentParser()
    p.add_argument("action", choices=["train", "dev", "test"])
    p.add_argument("output", type=Path)
    p.add_argument("--model", default="Qwen/Qwen2.5-7B-Instruct")
    p.add_argument("--adapter")
    p.add_argument("--instruction", default=INSTRUCTION)
    p.add_argument("--training-data", default="data/train.jsonl")
    args = p.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    set_seed(42)
    tok = AutoTokenizer.from_pretrained(args.model)
    ids = [tok.encode(label, add_special_tokens=False) for label in LABELS]
    assert all(len(x) == 1 for x in ids), ids
    label_ids = [x[0] for x in ids]
    model = AutoModelForCausalLM.from_pretrained(args.model, device_map={"": 0},
        torch_dtype=torch.bfloat16, quantization_config=BitsAndBytesConfig(load_in_4bit=True,
        bnb_4bit_quant_type="nf4", bnb_4bit_compute_dtype=torch.bfloat16))
    training = args.action == "train"
    path = Path(args.training_data if training else f"data/{args.action}.jsonl")
    rows = [json.loads(line) for line in path.read_text().splitlines()]
    prompts = [tok.apply_chat_template([{"role":"user","content":args.instruction+"\n"+r["text"]}],
               tokenize=True, add_generation_prompt=True) for r in rows]
    if training:
        model = prepare_model_for_kbit_training(model)
        model = get_peft_model(model, LoraConfig(task_type="CAUSAL_LM", r=8, lora_alpha=16,
            lora_dropout=0.05, target_modules=["q_proj","k_proj","v_proj","o_proj"]))
        optim = torch.optim.AdamW((v for v in model.parameters() if v.requires_grad), lr=1e-4)
        model.train()
        model.config.use_cache = False
        for start in range(0,len(rows),16):
            group_size = min(16,len(rows)-start)
            for j in range(start,start+group_size):
                tokens = prompts[j] + [label_ids[LABELS.index(rows[j]["label"])]]
                x = torch.tensor([tokens],device="cuda")
                target = torch.full_like(x,-100)
                target[0,-1] = x[0,-1]
                (model(input_ids=x,labels=target).loss/group_size).backward()
            torch.nn.utils.clip_grad_norm_(model.parameters(),1.0)
            optim.step()
            optim.zero_grad()
            print("trained",start+group_size,flush=True)
        model.save_pretrained(args.output)
        return
    if args.adapter:
        model = PeftModel.from_pretrained(model,args.adapter)
    model.eval()
    tok.padding_side = "left"
    with torch.inference_mode(), (args.output/"predictions.jsonl").open("x") as out:
        for start in range(0,len(rows),8):
            batch = tok.pad({"input_ids":prompts[start:start+8]},return_tensors="pt").to("cuda")
            scores = model(**batch).logits[:,-1,label_ids].float().cpu().tolist()
            for row, logits in zip(rows[start:start+8],scores):
                pred = LABELS[max(range(3),key=logits.__getitem__)]
                out.write(json.dumps(dict(row,pred=pred,logits=logits))+"\n")


if __name__ == "__main__":
    main()
