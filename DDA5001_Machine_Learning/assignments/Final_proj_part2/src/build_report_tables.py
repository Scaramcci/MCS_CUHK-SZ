"""Generate report tables from the actual exported scores and paired analysis.

Run from the extracted submission or pass explicit --run and --analysis paths.
No training or grading values are supplied by this script.
"""

import argparse
import csv
import json
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run", type=Path, default=Path("booking-run"))
    parser.add_argument("--analysis", type=Path, default=Path("analysis.json"))
    parser.add_argument("--out", type=Path, default=Path("report-tables"))
    args = parser.parse_args()
    analysis = json.loads(args.analysis.read_text())
    with (args.run / "scores/summary.csv").open(newline="") as source:
        rows = list(csv.DictReader(source))
    scores = {(r["variant"], r["benchmark"]): r for r in rows}
    arms = ("original", "sft", "opd", "teacher")
    labels = {"original": "Original", "sft": "SFT", "opd": "OPD", "teacher": "Teacher"}
    if len(rows) != 8 or set(scores) != {(a, b) for a in arms for b in ("math", "ifeval")}:
        raise ValueError("Expected exactly eight benchmark summaries")
    args.out.mkdir(parents=True, exist_ok=True)
    benchmark = []
    for arm in arms:
        values = [100 * float(scores[arm, task][f"pass@{k}"])
                  for task in ("math", "ifeval") for k in (1, 2, 4)]
        benchmark.append(labels[arm] + " & " + " & ".join(f"{v:.2f}" for v in values) + r" \\")
    (args.out / "benchmark.tex").write_text("\n".join(benchmark) + "\n")

    levels = []
    for level, stats in sorted(analysis["math_by_level"].items(), key=lambda kv: int(kv[0])):
        counts = [stats[k] for k in ("sft_wins", "opd_wins", "ties")]
        if sum(counts) != stats["questions"]:
            raise ValueError(f"Win/tie counts do not partition level {level}")
        fields = [str(level), str(stats["questions"])]
        fields += [f"{100 * stats['pass_at_1'][arm]:.2f}" for arm in arms]
        fields += [str(c) for c in counts]
        levels.append(" & ".join(fields) + r" \\")
    (args.out / "levels.tex").write_text("\n".join(levels) + "\n")

    transitions = []
    for arm in ("sft", "opd"):
        counts = [analysis["ifeval_transitions"][arm][k]
                  for k in ("retained", "lost", "gained", "still_failing")]
        if sum(counts) != 541:
            raise ValueError("IFEval transitions must partition all 541 prompts")
        transitions.append(arm.upper() + " & " + " & ".join(map(str, counts)) + r" \\")
    (args.out / "transitions.tex").write_text("\n".join(transitions) + "\n")
    original = float(scores["original", "math"]["pass@1"])
    teacher = float(scores["teacher", "math"]["pass@1"])
    recovery = {arm: {
        "gain_over_original_pp": 100 * (float(scores[arm, "math"]["pass@1"]) - original),
        "remaining_gap_to_teacher_pp": 100 * (teacher - float(scores[arm, "math"]["pass@1"])),
    } for arm in ("sft", "opd")}
    (args.out / "teacher-recovery.json").write_text(json.dumps(recovery, indent=2) + "\n")


if __name__ == "__main__":
    main()
