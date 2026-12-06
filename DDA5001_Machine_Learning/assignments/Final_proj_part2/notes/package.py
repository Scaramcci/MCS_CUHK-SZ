"""Add the report and actual analysis to the unchanged official export.

From the Part II directory, after compiling report/report.tex:
    python3 notes/package.py submission/part2-analysis.zip

An existing output is never overwritten. Member/contribution fields must be
completed by the group before the candidate is submitted.
"""

import argparse
import hashlib
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED

ROOT = Path(__file__).resolve().parents[1]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--export", type=Path,
                        default=ROOT / "local_artifacts/run-20261205/part2-analysis.zip")
    parser.add_argument("--report", type=Path, default=ROOT / "report/report.pdf")
    parser.add_argument("--analysis", type=Path,
                        default=ROOT / "results/run-20261205/analysis.json")
    args = parser.parse_args()
    additions = {
        "report.pdf": args.report,
        "analysis.json": args.analysis,
        "build_report_tables.py": ROOT / "src/build_report_tables.py",
    }
    for path in [args.export, *additions.values()]:
        if not path.is_file():
            raise SystemExit(f"Missing required input: {path}")
    if args.output.exists():
        raise SystemExit(f"Refusing to overwrite {args.output}; choose a new path or archive the previous candidate.")
    with ZipFile(args.export) as source:
        if source.testzip() is not None:
            raise ValueError("Official export failed its CRC check")
        members = source.namelist()
        if len(members) != len(set(members)):
            raise ValueError("Official export contains duplicate member names")
        for name in members:
            path = Path(name)
            if path.is_absolute() or ".." in path.parts:
                raise ValueError(f"Unsafe archive path: {name}")
            if path.suffix.lower() in {".safetensors", ".pt", ".pth", ".bin", ".ckpt"}:
                raise ValueError(f"Weights or binary checkpoint found in export: {name}")
        for name in ("analysis_exercises.py", "analyze_results.py", "check_analysis.py",
                     "pass_rates.py", "inspect_trajectory.py"):
            if source.read(name) != (ROOT / "src" / name).read_bytes():
                raise ValueError(f"Exported code differs from the checked local source: {name}")
        args.output.parent.mkdir(parents=True, exist_ok=True)
        with ZipFile(args.output, "x", ZIP_DEFLATED) as target:
            for name in members:
                if name not in additions:
                    target.writestr(name, source.read(name))
            for name, path in additions.items():
                target.write(path, name)
    with ZipFile(args.output) as check:
        if check.testzip() is not None:
            raise ValueError("Final archive failed its CRC check")
    with args.output.open("rb") as stream:
        digest = hashlib.file_digest(stream, "sha256").hexdigest()
    print(f"Created {args.output}\nSHA-256: {digest}")


if __name__ == "__main__":
    main()
