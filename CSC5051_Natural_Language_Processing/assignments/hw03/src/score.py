"""Summarize saved predictions without rerunning inference."""
import argparse
import json
from collections import Counter
from pathlib import Path


def score(path):
    rows = [json.loads(line) for line in path.read_text().splitlines()]
    pairs = Counter((r["label"], r["pred"]) for r in rows)
    f1 = {}
    for label in ("negative", "neutral", "positive"):
        actual = sum(n for (gold, _), n in pairs.items() if gold == label)
        predicted = sum(n for (_, pred), n in pairs.items() if pred == label)
        f1[label] = 2*pairs[label,label]/(actual+predicted) if actual+predicted else 0
    return {"n":len(rows),"accuracy":sum(r["label"]==r["pred"] for r in rows)/len(rows),
            "macro_f1":sum(f1.values())/3,"class_f1":f1,
            "confusion":{f"{a}/{b}":n for (a,b),n in sorted(pairs.items())}}


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("predictions",type=Path)
    print(json.dumps(score(parser.parse_args().predictions),indent=2))
