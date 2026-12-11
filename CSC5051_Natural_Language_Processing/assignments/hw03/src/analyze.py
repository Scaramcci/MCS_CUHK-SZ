"""Select a targeted instruction from baseline failures and fit a class-bias correction on dev."""
from collections import Counter
import json
from pathlib import Path
import argparse
from score import score

LABELS = ["negative", "neutral", "positive"]
RULES = {
    "neutral": "Treat factual announcements without a stated financial impact as neutral.",
    "negative": "Falling earnings, widening losses, and reduced guidance are negative even for profitable companies.",
    "positive": "Improving earnings, narrowing losses, and raised guidance are positive even for loss-making companies."
}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("mode",choices=["instruction","calibrate"])
    parser.add_argument("predictions",type=Path)
    parser.add_argument("output",type=Path)
    args = parser.parse_args()
    args.output.mkdir(parents=True,exist_ok=False)
    rows = [json.loads(l) for l in args.predictions.read_text().splitlines()]
    fails = [r for r in rows if r["label"]!=r["pred"]]
    missed = Counter(r["label"] for r in fails)
    target = max(LABELS,key=lambda x:missed[x])
    if args.mode=="instruction":
        result = {"target":target,"rule":RULES[target],"missed":missed}
    else:
        missed.subtract(r["pred"] for r in fails)
        target = max(LABELS,key=lambda x:missed[x])
        scores = {}
        for bias in [0,0.25,0.5,1.0]:
            path = args.output/f"bias-{bias}.jsonl"
            with path.open("x") as out:
                for row in rows:
                    logits = row["logits"].copy()
                    logits[LABELS.index(target)] += bias
                    pred = LABELS[max(range(3),key=logits.__getitem__)]
                    out.write(json.dumps(dict(row,pred=pred))+"\n")
            scores[bias] = score(path)["macro_f1"]
        result = {"target":target,"dev_macro_f1":scores,"bias":max(scores,key=scores.get)}
    result["motivating_examples"] = [r for r in fails if r["label"]==target][:3]
    (args.output/"decision.json").write_text(json.dumps(result,indent=2))


if __name__=="__main__":
    main()
