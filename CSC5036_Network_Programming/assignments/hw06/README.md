# HW06 — Collective Communication

## Task and deadline
Source: [Assignment-6.md](Assignment-6.md), Parts 1–4, due 2026-12-13 23:59 UTC+8.
Original teacher archive remains unchanged. Working copy: `src/Assignment-6/`.

## Status
Implementation completed for the six mandatory functions. Independent verification passed all 71 teacher assertions with an isolated port-selection adaptation and additional TCP boundary checks; the original local harness exhibited a documented port collision. The unmodified teacher suite also passed all 71 tests on EC2 (73.60 seconds). All eight SSH probes succeeded, and console inspection confirmed consistent Unlimited CPU credit mode. Real EC2 ping-pong and N=4/N=8 measurements completed on 2026-12-06. All 88 collective data points and five required plots are available in the working tree. The English report and exact submission ZIP passed independent verification and final review for mandatory Parts 1–4. See notes/verification.md and notes/review.md. Bonus was not attempted.
User confirmed in chat on 2026-12-06 that TA permits running the user's experiments in a classmate's account. This approval is user-reported, not independently verified by the agent.

## Local tests
Run from this directory:

```bash
env -u PYTHONPATH PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 .venv/bin/python -m pytest src/Assignment-6/tests/test_correctness.py -v
```
Dependencies: `src/Assignment-6/requirements.txt`; captured installed versions: `results/selftest-20261206/requirements-frozen.txt`.
The first test attempt was blocked by unrelated system ROS pytest plugins before tests ran; it is preserved separately from the isolated rerun.

## Evidence and data
- [Plan](notes/plan.md)
- Self-tests: `results/selftest-20261206*/`.
- Independent verification: `notes/verification.md`.
- EC2 CSVs stay local in the teacher-prescribed `raw_data/` path within the working tree and final school package; globally ignored by Git.
- PEM credentials are ignored, used only by local SSH, and excluded from all uploads and submission files.
- Completed identifying configuration stays local; a credential-free template remains in the original archive.

Reviewed submission: `submission/226040255_hw6.zip`. It contains the required real CSVs, five plots, code, configuration and report. No work has been uploaded to Blackboard.
