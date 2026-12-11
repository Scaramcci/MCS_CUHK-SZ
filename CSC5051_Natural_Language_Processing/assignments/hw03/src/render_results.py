"""Render both RSI trajectories and the financial classification table."""
import json
import sys
import tarfile
from pathlib import Path
import matplotlib.pyplot as plt
from score import score

work = Path(sys.argv[1])
root = Path(__file__).resolve().parents[1]
report = root/"report"
def read(name):
    return json.loads((work/name).read_text())

bias = read("round2/decision.json")["bias"]
paths = ["base/predictions.jsonl","sft/predictions.jsonl","prompt/predictions.jsonl",f"round2/bias-{bias}.jsonl"]
scores = [score(work/path) for path in paths]
final = read("final-score.json")
frozen = read("frozen.json")
with tarfile.open(root/"data/tutorial-evidence.tgz") as archive:
    tutorial = json.load(archive.extractfile("tutorial-dev/rsi_ckpt/progress.json"))
    tutorial_test = json.load(archive.extractfile("tutorial-dev/r3-final-test.json"))["accuracy"]
fig,axes = plt.subplots(1,2,figsize=(8,3))
names = ["Base","SFT","R1","R2"]
for ax,x,y,test,title,metric in [
    (axes[0],["R0","R1","R2","R3"],list(tutorial.values()),tutorial_test,"GSM8K tutorial","Accuracy"),
    (axes[1],names,[r["macro_f1"] for r in scores],final["macro_f1"],"Financial PhraseBank","Macro-F1")]:
    ax.plot(x,[100*v for v in y],"o-",label="Dev")
    ax.axhline(100*test,ls="--",label="Selected: hidden test")
    ax.set(title=title,ylabel=metric+" (%)")
    ax.grid(alpha=.2)
    ax.legend(fontsize=8)
fig.tight_layout()
fig.savefig(report/"curve.pdf")
lines=[r"\begin{center}\begin{tabular}{lrrrrr}\toprule",
       r"Configuration & Accuracy & Macro-F1 & Negative F1 & Neutral F1 & Positive F1\\\midrule"]
for name,row in zip(names+["Final (test)"],scores+[final]):
    values=[row["accuracy"],row["macro_f1"]]+[row["class_f1"][k] for k in ["negative","neutral","positive"]]
    lines.append(name+" & "+" & ".join(f"{100*v:.1f}" for v in values)+r"\\")
lines.extend([r"\bottomrule\end{tabular}\end{center}",
              r"\begin{figure}[h]\centering\includegraphics[width=\linewidth]{curve.pdf}\caption{Development and one-shot hidden evaluation.}\end{figure}",
              f"The development minus test difference was {100*(frozen['macro_f1']-final['macro_f1']):+.1f} macro-F1 points for the selected financial classifier."])
(report/"results.tex").write_text("\n".join(lines))
