"""Independent synthetic tests; these fixtures are not experiment results."""
from copy import deepcopy
from fractions import Fraction
from hashlib import sha256
from itertools import product
from math import comb, isclose
from pathlib import Path
import ast
import importlib.util
import json
import platform
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[3]
SRC = ROOT / "src"
UPSTREAM = ROOT / "local_artifacts/upstream/CUHKSZ-Course-DDA5001-26Fall-e99c89d/p2"
OUT = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
spec = importlib.util.spec_from_file_location("tested_analysis", SRC / "analysis_exercises.py")
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)
ARMS = ("original", "teacher", "sft", "opd")

def expected_math(rows):
    result = {}
    for level in {row["level"] for row in rows}:
        group = [row for row in rows if row["level"] == level]
        n = len(group)
        # Independently use the handbook's unbiased combinatorial estimator.
        rates = {
            arm: float(sum((1 - Fraction(comb(4 - row["correct_draws"][arm], 1), comb(4, 1))
                            for row in group), Fraction()) / n)
            for arm in ARMS
        }
        wins = [row["correct_draws"]["sft"] - row["correct_draws"]["opd"] for row in group]
        result[level] = {"questions": n, "pass_at_1": rates,
                         "sft_wins": sum(x > 0 for x in wins),
                         "opd_wins": sum(x < 0 for x in wins),
                         "ties": wins.count(0)}
    return result

def expected_transitions(rows):
    original = {row["id"] for row in rows if row["correct_draws"]["original"] > 0}
    universe = {row["id"] for row in rows}
    result = {}
    for arm in ("sft", "opd"):
        passed = {row["id"] for row in rows if row["correct_draws"][arm] > 0}
        result[arm] = {"retained": len(original & passed), "lost": len(original - passed),
                       "gained": len(passed - original),
                       "still_failing": len(universe - (original | passed))}
    return result

def check(rows):
    before = deepcopy(rows)
    actual = module.math_by_level(rows)
    expected = expected_math(rows)
    assert actual.keys() == expected.keys()
    for level, metrics in actual.items():
        assert metrics.keys() == expected[level].keys()
        for key in ("questions", "sft_wins", "opd_wins", "ties"):
            assert metrics[key] == expected[level][key]
        assert sum(metrics[key] for key in ("sft_wins", "opd_wins", "ties")) == metrics["questions"]
        assert metrics["pass_at_1"].keys() == set(ARMS)
        for arm in ARMS:
            assert isclose(metrics["pass_at_1"][arm], expected[level]["pass_at_1"][arm],
                           rel_tol=0, abs_tol=1e-15)
    assert module.ifeval_transitions(rows) == expected_transitions(rows)
    assert rows == before, "Inputs must not be mutated"
    assert module.math_by_level(iter(rows)) == actual
    assert module.ifeval_transitions(iter(rows)) == expected_transitions(rows)

hashes = {}
changed = []
for source in sorted(UPSTREAM.rglob("*")):
    if source.is_file():
        name = source.relative_to(UPSTREAM).as_posix()
        target = SRC / name
        assert target.is_file(), f"Missing supplied file: {name}"
        hashes[name] = sha256(target.read_bytes()).hexdigest()
        if source.read_bytes() != target.read_bytes():
            changed.append(name)
assert changed == ["analysis_exercises.py"], changed
old = ast.parse((UPSTREAM / "analysis_exercises.py").read_text())
new = ast.parse((SRC / "analysis_exercises.py").read_text())
for tree in (old, new):
    for node in tree.body:
        if isinstance(node, ast.FunctionDef):
            assert node.name in {"math_by_level", "ifeval_transitions"}
            node.body = node.body[:1]  # keep each original docstring and signature
assert ast.dump(old) == ast.dump(new), "Changes outside the two function implementations"

check([])
rows = []
for index, counts in enumerate(product(range(5), repeat=4)):
    for level in range(1, 6):
        check([{"id": "singleton", "level": level, "correct_draws": dict(zip(ARMS, counts))}])
    rows.append({"id": f"synthetic-{index}", "level": 1 + index % 5,
                 "correct_draws": dict(zip(ARMS, counts))})
check(rows)
check(list(reversed(rows)))
check(rows[:151] + rows[230:401])
check([row for row in rows if row["level"] in (1, 5)])
assert module.math_by_level([]) == {}, "Absent levels should not be invented"

command = [sys.executable, "-B", str(SRC / "check_analysis.py")]
run = subprocess.run(command, cwd=SRC, text=True, capture_output=True)
(OUT / "supplied-check.txt").write_text(run.stdout + run.stderr)
(OUT / "supplied-check.exit").write_text(str(run.returncode) + "\n")
assert run.returncode == 0, run.stdout + run.stderr
record = {"executor": "/root/verify_p2", "python": sys.version, "platform": platform.platform(),
          "supplied_files_compared": len(hashes), "changed_supplied_files": changed,
          "source_sha256": hashes, "singleton_cases": 3125,
          "aggregate_cases": 4, "empty_case": True,
          "input_mutation_checked": True, "single_pass_iterators_checked": True,
          "metric_abs_tolerance": 1e-15, "supplied_check_command": command,
          "supplied_check_exit": run.returncode,
          "scope": "analysis code only; synthetic fixtures are not measured results"}
(OUT / "verification.json").write_text(json.dumps(record, indent=2) + "\n")
print(json.dumps({k: v for k, v in record.items() if k != "source_sha256"}, indent=2))
print("PASS: independent analysis-code checks")
