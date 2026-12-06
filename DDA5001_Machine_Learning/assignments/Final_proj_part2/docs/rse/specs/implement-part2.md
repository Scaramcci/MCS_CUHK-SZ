# Implementation: Part II

Executor: `/root`; started 2026-12-05. Status: implementation, training, evaluation, downloads and independent technical verification complete; independent candidate review complete (v2; contribution fields intentionally blank). Plan: [plan-part2.md](plan-part2.md); requirements mapping: [notes/plan.md](../../../notes/plan.md).

## Implemented and checked

The two permitted bodies in `src/analysis_exercises.py` are implemented. All supplied surrounding files remain unchanged relative to course commit `e99c89ddb7f4f762b5f9f7243afccaf0061f95e4`. Original tests failed before implementation and passed afterward; independent code verification covers exhaustive legal correct-draw combinations and grouped/empty/iterator inputs. A separate `src/build_report_tables.py` derives LaTeX tables and teacher-recovery values from actual exported outputs.

The original `bash run.sh` completed on the authorized RTX A6000 server with exit status 0. SFT completed 64 updates in 187.125 seconds with 9.07656 GiB peak allocated GPU memory. OPD completed 160 updates in 6,358.541 seconds with 21.99364 GiB peak; 153 trajectories ended naturally and 7 reached the default 3,072-token cap. Both trainers used seed 42 and the same 160-question panel. All four adapter/benchmark evaluations completed; the original run took 12,711 seconds from training start to the final benchmark summary.

## Local backups and independent validation

Both complete training directories are downloaded under `local_artifacts/run-20261205/booking-run/`. Separate final adapter copies are in `checkpoints/run-20261205/{sft-adapter,opd-adapter}`. All 50 training output files match the remote SHA-256 manifest. OPD snapshots at 40/80/120 records are preserved and independently match byte prefixes of the final 160-record trajectory file. Original archives and manifests remain in the same ignored local artifact directory.

Independent Verifier `/root/verify_p2` has checked code, both training records and adapter backups; see [verification](../../../notes/verification.md). Final verification also covers all eight score files, all 8,328 new response labels, summary.csv, independently aggregated analysis, all 62 output hashes and the original 23-member export. Only the four documented supplied teacher labels differ on replay. Report and candidate approval belongs to the distinct Reviewer `/root/review_p2`.

## Reproducibility

The original setup and launcher commands are preserved verbatim in `local_artifacts/setup-start/setup/{install.sh,download-models.py,download-models.sh,run-when-ready.sh}`. They contain the actual remote working path and are kept outside Git. Frozen SFT/OPD/eval dependencies, model/input/asset hashes and environment checks are in `results/setup/`. All fixed model revisions match the supplied README. The observed source branch was master; another user/session committed workspace files during execution, and this session did not commit or push.

Public dependency downloads on the server were initially slow. A separate local cache was downloaded using `notes/download_wheels.py` and checked against PyPI SHA-256. The original remote installation finished before the fallback wheels were needed; the fallback was not used to change package versions. One idle SSH transfer connection stalled; a new keepalive connection completed the transfer, and hashes were checked afterward. No training restart or hyperparameter change was made.

The raw benchmark assets and graders are downloaded to ignored `src/assets/`; all 85 asset files match the remote hashes. A warning from Transformers 4.57.3 incorrectly routes saved Qwen3 configurations through its Mistral-warning branch. Investigation of the installed source and an actual comparison of all 1,041 benchmark prompts found identical token IDs, backend tokenizer and special token IDs before/after saving; no tokenizer fix was applied. Evidence: `results/setup/tokenizer-parity.json`. The vLLM C++ extension also imports successfully.

## Known reference-data finding

Full independent CPU replay of provided reference scores found four teacher-MATH labels for `test/prealgebra/1233.json` that differ under the current pinned grader. Actual remote replay confirms this. Keep the supplied labels unchanged for the required benchmark and teacher-recovery tables; the report note states that regrading would add 0.20 percentage points to each teacher MATH pass@k. Details and evidence are in [report-evidence](../../../notes/report-evidence.md).

## Delivery

Complete raw outputs, all logs, the original export and both adapters are locally preserved. `results/run-20261205/analysis.json` is byte-identical to the remote analysis. The two-page report has been compiled and both rendered pages inspected; `results/run-20261205/report-build.json` records its source hashes. The candidate `local_artifacts/candidate/part2-analysis.zip` passed independent review and revision review, SHA-256 `1781d9189f9ad66b34ce6b3f3e37fe57c742e015484ccd6114c0d5cfba11f08e`. The user explicitly requested blank member/contribution fields; the final candidate must retain those blanks and be identified as awaiting that completion. No Blackboard upload is authorized.
