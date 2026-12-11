"""Evaluate the tutorial's chosen R3 configuration once on the reserved GSM8K split."""
import json
import os
from pathlib import Path
import torch
from transformers import set_seed
from peft import PeftModel

root = Path(__file__).resolve().parents[1]
cells = json.loads((root/"Ref_code_RSI_Baseline.ipynb").read_text())["cells"]
os.chdir(root/"tutorial-dev")
set_seed(42)
for i in [6,8,12,13,29]:
    src = "".join(cells[i]["source"]).replace('"Qwen/Qwen2.5-0.5B"',repr(str(root/"models/tutorial")))
    exec(compile(src,f"cell-{i}","exec"))
model = PeftModel.from_pretrained(model,"rsi_ckpt/round1_adapter")
cfg = json.loads(Path("best_cfg.json").read_text())
with Path("r3-final-test.json").open("x") as f:
    acc, rows = evaluate(model,test,prompt_builder=prompt_builder_from_config(cfg),desc="Final GSM8K")
    json.dump({"accuracy":acc,"records":rows},f)
