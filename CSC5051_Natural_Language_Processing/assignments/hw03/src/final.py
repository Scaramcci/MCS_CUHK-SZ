"""Freeze the best dev configuration, then evaluate and calibrate the hidden split once."""
import json
from pathlib import Path
import subprocess
import sys
from finance import LABELS, INSTRUCTION
from score import score

root = Path("results")
round1 = json.loads((root/"round1/decision.json").read_text())
round2 = json.loads((root/"round2/decision.json").read_text())
configs = [("base",None,INSTRUCTION,0),("sft","checkpoints/sft",INSTRUCTION,0)]
prompt = INSTRUCTION+" "+round1["rule"]
for bias in round2["dev_macro_f1"]:
    configs.append((f"round2/bias-{bias}.jsonl","checkpoints/sft",prompt,float(bias)))


def dev_metric(cfg):
    path = root/cfg[0]
    return score(path if path.suffix else path/"predictions.jsonl")["macro_f1"]


config = max(configs,key=dev_metric)
name,adapter,instruction,bias = config
with (root/"frozen.json").open("x") as out:
    json.dump(dict(dev=name,macro_f1=dev_metric(config),instruction=instruction,adapter=adapter,
                   bias=bias,target=round2["target"]),out,indent=2)
cmd = [sys.executable,"src/finance.py","test","results/test-raw","--model","models/finance",
       "--instruction",instruction]
if adapter:
    cmd += ["--adapter",adapter]
subprocess.run(cmd,check=True)
with (root/"final-predictions.jsonl").open("x") as out:
    for line in (root/"test-raw/predictions.jsonl").read_text().splitlines():
        row = json.loads(line)
        logits = row["logits"].copy()
        logits[LABELS.index(round2["target"])] += bias
        row["pred"] = LABELS[max(range(3),key=logits.__getitem__)]
        out.write(json.dumps(row)+"\n")
(root/"final-score.json").write_text(json.dumps(score(root/"final-predictions.jsonl"),indent=2))
