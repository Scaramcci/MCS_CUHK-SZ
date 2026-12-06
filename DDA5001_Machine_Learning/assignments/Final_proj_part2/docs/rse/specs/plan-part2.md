# Implementation Plan: Part II

Date: 2026-12-05. Author: `/root`. Status: implementation and independent technical verification complete; independent v2 candidate review complete; execution authorized by the user's request to complete the assignment.

The task-level [plan](../../../notes/plan.md) is the authoritative requirements-to-evidence mapping. [Research](research-part2.md) records the inspected supplied implementation and deployment contract.

## Current and desired state

The initial supplied `src/analysis_exercises.py` raised NotImplementedError. The desired state is two passing functions, the default completed SFT/OPD run, fully matched evaluations, local raw outputs and adapter backups with hashes, analysis.json and a report/ZIP candidate. Contribution fields remain blank as requested.

## Scope and approach

Only the two TODO bodies change; no hyperparameter search, modified grader, extra training repeats, external submission or Git publication. Teacher files are preserved in the fixed snapshot. Work stays on master under the explicit repository rule. Separate scripts handle environment setup, backup and report assembly.

## Phases and commands

1. Before implementation: `python3 src/check_analysis.py`, capture its expected NotImplementedError. Implement grouping with per-arm totals / (4 * count) and per-question SFT/OPD comparisons; implement Boolean pass@4 transitions. Rerun the unchanged checker after editing. Compare every supplied file against the snapshot. This phase has passed self-checks.
2. In the remote project directory, run `bash setup/install.sh` to create the README-pinned environments, then `env/eval/bin/python prepare.py`. Stage the exact two model revisions listed in `src/common.py`. Capture freezes and hashes before `bash run.sh` with the README P2_* environment variables. Preserve logs/exit code even on failure.
3. After successful evaluation, run `python3 export_analysis.py`, download the archive and both adapters. Compare remote/local SHA-256; locally run `python3 check_analysis.py` and `python3 analyze_results.py booking-run/scores > analysis.json`. The analysis must agree with summary.csv and independently aggregated counts.
4. Inspect actual matched trajectories with `inspect_trajectory.py`, create the required report and render it. Package report.pdf/analysis.json/custom scripts with the official export into a candidate `part2-analysis.zip`. Verify archive CRC, required members, no weights, and PDF page count.
5. Independent Verifier checks code/results/backup. A distinct Reviewer checks the actual candidate. Any material modification invalidates affected prior checks. Contribution completion remains the user's step.

## Success criteria and testing

Automated: unchanged teacher checker passes; 160 shared training questions; SFT/OPD step counts 64/160; eight complete score files with 2000 or 2164 records; matched protocols; successful analyses; every downloaded hash matches; no model weights in ZIP; PDF within stated page limits. Independent tests cover empty input, noncontiguous levels, all correct-draw combinations and conservation of transition counts.

Manual: every selected response interpretation matches saved text; reports distinguish observed comparison from causal claims; PDF legible; contributions blank by explicit user instruction. No clean-room full training reproduction is claimed; rerunning the deterministic standard-library analysis locally provides a clean-environment reproduction of reported derived statistics.

## Provenance

Preserve source/data/model revisions and hashes, interpreter/dependency versions, hardware, seeds, launcher command, exit codes and time records. Remote clock differs slightly from client clock; user-facing dates use Asia/Shanghai. See results/setup and eventual run manifests.
