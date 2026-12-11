"""Write case comparisons and the measured calibration ablation."""
import json
import sys
from pathlib import Path

work=Path(sys.argv[1])
out=Path(__file__).resolve().parents[1]/"report/analysis.tex"
def read(path):
    return json.loads((work/path).read_text())
def mapped(path):
    rows=[json.loads(line) for line in (work/path).read_text().splitlines()]
    return {r["text"]:r for r in rows}
def tex(text):
    for c in "&%_$#":
        text=text.replace(c,chr(92)+c)
    return text.replace("−","-").replace("’","'")
one=read("round1/decision.json")
two=read("round2/decision.json")
prompt=mapped("prompt/predictions.jsonl")
bias=mapped(f"round2/bias-{two['bias']}.jsonl")
paras=[f"The first round targeted {one['target']}, the gold class with the largest number of missed examples after SFT. We appended the instruction: {tex(one['rule'])} The original training prompt and the inference-only variant differ by this one sentence.",
       f"The second round targeted {two['target']}, the class with the largest deficit in predicted frequency. We added a constant to its logit, leaving the other two scores fixed. Dev macro-F1 for each offset was "+", ".join(f"{k}: {100*v:.2f}" for k,v in two['dev_macro_f1'].items())+". The zero offset serves as a control."]
for i,(decision,after) in enumerate([(one,prompt),(two,bias)],1):
    samples=decision["motivating_examples"]
    if samples:
        r=samples[0]
        paras.append(f"\\paragraph{{Round {i} case.}} {tex(r['text'])} Gold: {r['label']}. Before: {r['pred']}. After: {after[r['text']]['pred']}.")
paras.append("Unanimously annotated news sentences may be easier to classify than disputed statements. Only 27 negative sentences enter the development split. A single relabeled negative example can appreciably affect negative F1 and configuration selection. A future evaluation could repeat development experiments across several seeds and assess disputed examples on a separately reserved split.")
out.write_text("\n\n".join(paras)+"\n")
