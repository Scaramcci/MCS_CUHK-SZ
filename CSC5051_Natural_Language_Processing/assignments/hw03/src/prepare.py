"""Create deterministic, stratified Financial PhraseBank partitions from the original ZIP."""
import hashlib
import json
import random
from collections import Counter, defaultdict
from pathlib import Path
from zipfile import ZipFile

DATA = Path(__file__).resolve().parents[1] / "data"
ARCHIVE = DATA / "FinancialPhraseBank-v1.0.zip"
LABELS = ("negative", "neutral", "positive")


def main():
    with ZipFile(ARCHIVE) as archive:
        raw = archive.read("FinancialPhraseBank-v1.0/Sentences_AllAgree.txt")
    unique = {}
    for line in raw.decode("latin-1").splitlines():
        text, label = line.rsplit("@", 1)
        text = " ".join(text.split())
        assert label in LABELS
        key = text.casefold()
        if key in unique and unique[key]["label"] != label:
            raise ValueError(f"Conflicting labels for {text!r}")
        unique[key] = {"text": text, "label": label}

    groups = defaultdict(list)
    for record in unique.values():
        groups[record["label"]].append(record)
    rng = random.Random(42)
    splits = defaultdict(list)
    for group in groups.values():
        rng.shuffle(group)
    for name, size in [("test", 200), ("dev", 200), ("train", 1500)]:
        total = sum(map(len, groups.values()))
        quotas = {label: size * len(group) / total for label, group in groups.items()}
        counts = {label: int(q) for label, q in quotas.items()}
        for label in sorted(quotas, key=lambda k: quotas[k]-counts[k], reverse=True)[:size-sum(counts.values())]:
            counts[label] += 1
        for label, count in counts.items():
            splits[name].extend(groups[label][:count])
            del groups[label][:count]
        rng.shuffle(splits[name])
        payload = "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in splits[name])
        (DATA / f"{name}.jsonl").write_text(payload, encoding="utf-8")
        print(name, len(splits[name]), dict(Counter(r["label"] for r in splits[name])),
              hashlib.sha256(payload.encode()).hexdigest())


if __name__ == "__main__":
    main()
