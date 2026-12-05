# Research: Part II supplied workflow

Date: 2026-12-05. Scope: supplied code and deployment requirements. Executor: `/root`.

## Question / Scope

Identify the teacher-defined implementation boundary, actual training/evaluation protocol, and local-backup requirements before running on the authorized server. Course source commit: `e99c89ddb7f4f762b5f9f7243afccaf0061f95e4`; workspace commit: `208f229448b7f691d1c735e29f66f083139af001` with new Part II files.

## Codebase Findings

- `../../../src/AGENTS.md:3` permits only two TODO edits in the supplied files. Additional separate inspection/plotting scripts are permitted. Tests, trainers, evaluation and data stay unchanged.
- `../../../src/run.sh:9` sets seed 42; the script computes SFT steps as max(64, ceil(N/8)), OPD steps as N, and requires one observed rollout per panel question. With N=160 these are 64 and 160 updates. `run.sh:96` evaluates four sampled responses for each adapter and benchmark; `run.sh:101` validates the matched output protocol before summary generation.
- `../../../src/analysis_exercises.py:4` specifies per-level fractions over four draws; `ifeval_transitions` counts each prompt once at at-least-one-success. Raw correct-draw sums are divided by 4 times each group's question count.
- `../../../src/analyze_results.py:16` validates all four arms, draw completeness and matching prompts/seeds/sampling/budget/level before constructing paired records.
- `../../../src/export_analysis.py:7` defines a portable archive without adapter weights. Full local adapter backups therefore require a separate transfer and checksum manifest.
- `../../../src/README.md:9` specifies Python 3.12 and three pinned environments. The server has an idle A6000 with 48 GB, driver 570.124.06; existing system Python 3.8 is unsuitable. A project-specific Python 3.12 and isolated environments are being staged.

## Synthesis

Part I's experimental records provide a backup pattern, while Part II uses a distinct model/task/training pipeline. No Part I model is reused. Only the two analysis functions need implementing; deployment follows the supplied Option B and unmodified launcher. Fixed upstream snapshot and data remain in ignored local storage. The user requested blank contribution fields; the candidate report must preserve them and be described as pending completion.

## References / Sources

- Teacher handbook, pp.2–6, especially §3.3 and §3.4 (original PDF at project root).
- [Fixed course source](https://github.com/CUHKSZ-Course/DDA5001-26Fall/tree/e99c89ddb7f4f762b5f9f7243afccaf0061f95e4/p2).
- [Execution plan](../../../notes/plan.md).
