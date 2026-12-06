# Third-seed execution

2026-12-05, Implementer: Codex root. Authorized scope: six additional seed-3407 trainings, six evaluations, merged reporting and independent checks.

Remote A6000 was idle at preflight; training code, protocol and frozen data match original hashes. Main packages match the original environment. Two protocol tests and L-U seed3407 smoke passed. `python -m pip freeze` failed because the uv-created venv has no pip; dependencies were instead captured through importlib.metadata, without changing the environment.

Queue launched remotely from `/226040255/nlp_b9_probe/project` with `HF_HOME=/226040255/nlp_b9_probe/cache/hf`, `TOKENIZERS_PARALLELISM=false`, `OMP_NUM_THREADS=4`:

```bash
nohup ../.venv/bin/python src/run_queue.py --prefix seed-extension-v1 --config configs/seed-extension.json --skip-base > results/seed-extension-v1-queue.stdout.txt 2>&1 < /dev/null &
```

PID at launch: 2090. Status: running, results not yet obtained. Original formal-v1 evidence remains unchanged. Queue/config preflight was independently checked; final evidence and report review are pending.

## Completed formal extension

All six trainings and six evaluations exited 0, without retry. Queue UTC: 2026-12-05T11:39:36.914407 through 13:08:16.670259; last training ended 13:05:34.369466. Training wall time 1h25m57s; full queue 1h28m40s. All inputs/weights/raw predictions and logs are now local. Training archive SHA256: 87702420fdfa06892038c697d0c486422ff1b4e56ddf336cf7393225c0862df5, matching remote.

Local analysis attempts: the first unpack command used a project-relative -C while already inside the project, so extraction failed and summary correctly rejected missing evaluation files. Corrected extraction and all three analysis scripts completed successfully. A poster update helper initially used the wrong working directory; rerunning from the project root succeeded. Neither issue affected training, scoring or existing evidence.

Three-seed headline: L-L 95.25994 ± 0.46347%, L-U and A-B 95.18349 ± 0.34404%. L-L paired net changes +2,+3,-3; its initial consistent-gain claim is replaced by a seed-dependent comparison. All adapted outputs remain valid. Report/poster text and talk have been rewritten accordingly. Independent verification and final candidate review are recorded by their respective agents.

## Final local delivery

Independent Verifier passed the extension and merged statistics, all 62 added checkpoint files, and exact prediction reproduction for seed3407 L-U/Q-U/A-B in the separate environment. Independent Reviewer passed the actual b9-v5 candidate after the cost-plot leader-line correction. ZIP SHA256: 4e00087fc009348ce00e2e098735594d429be9357cb850d436db40fdbdb27d21; 198 manifest-listed files plus the manifest. Previous candidates remain under results/submission-history. Member information, real contributions, public-repository publication and school submission remain team actions. No Git commit or push was made.
