# B9: Allocation under a fixed adaptation budget

Course: CSC5051 Natural Language Processing. This project compares uniform, attention-heavy, MLP-heavy and late-layer-heavy LoRA allocations, followed by matched-protocol QLoRA and sequential bottleneck adapters.

## Status

All 18 formal trainings (six methods × three seeds) and 20 final evaluations are complete. Late-layer LoRA has the highest mean strict accuracy, **95.26 ± 0.46%**, versus **95.18 ± 0.34%** for uniform LoRA, but paired changes are +2, +3 and −3 correct examples. The third seed was added after reviewing the first two; no other training setting changed. The adapter matches uniform LoRA’s mean with **39.8% less observed update time**; QLoRA reaches **94.57 ± 0.29%** with **17.5% less peak allocated memory**. These results support resource trade-offs rather than a stable allocation ranking. Authors and actual contributions remain blank. No publication or school submission has been performed.

The authoritative assignment is [the course guide](requirement/NLP-Final-Project-Guide-2026.pdf), pp. 4–6 and B9 on p. 22. The English report has a six-page main-text limit. Poster deadline: 2026-12-17 17:00; presentation: 2026-12-18; report: 2026-12-25 23:59 (Asia/Shanghai).

## Environment

The tested machine is one NVIDIA RTX A6000 48 GB, driver 570.124.06. GPU sharing may affect timing. Python 3.11.18, PyTorch 2.7.1+cu126, Transformers 4.57.6, PEFT 0.18.0, Adapters 1.3.0, bitsandbytes 0.50.2 and Datasets 3.5.0 were used. See [the frozen dependency list](results/server-probe-20261129/requirements-frozen.txt).

From this project directory, create a Python 3.11 environment and install the lock:

```bash
python3.11 -m venv .venv
.venv/bin/python -m pip install --extra-index-url https://download.pytorch.org/whl/cu126 -r results/server-probe-20261129/requirements-frozen.txt
```

The CUDA driver must support the PyTorch CUDA runtime. Model loading during training is offline; cache the pinned model before running:

```bash
.venv/bin/python -c "from huggingface_hub import snapshot_download; snapshot_download('Qwen/Qwen2.5-1.5B', revision='8faed761d45a263340a0528343f099c05c9a4323')"
.venv/bin/python src/run_experiment.py prepare
```

`prepare` downloads the pinned `stanfordnlp/sst2` revision from the configuration and writes `data/frozen.json` plus `results/data-manifest.json`. It rejects an existing frozen snapshot. Do not delete or silently overwrite earlier experiment evidence when reproducing; use a fresh project copy or archive it first.

## Protocol and commands

All commands below run from this directory. `configs/experiment.json` specifies the frozen model/data revisions, training settings and seeds. Train and dev contain 5,000 and 1,000 balanced examples sampled from official train. Official validation (872 examples) is held out as the final test. Normalized exact duplicates are removed across partitions; sentence-family overlap among SST-2 phrases is not checked.

```bash
.venv/bin/python src/run_experiment.py smoke --method L-U --seed 42 --run-id smoke-new-L-U
.venv/bin/python src/run_queue.py --prefix formal-new
```

The default original queue runs 12 trainings (six configurations × two seeds), then 12 final-checkpoint evaluations and two base controls. It stops on failure without automatic retry. Use a new prefix for a separate authorized experiment. The same prefix cannot overwrite an existing queue. Individual commands:

```bash
.venv/bin/python src/run_experiment.py train --method L-U --seed 42 --run-id example-L-U-s42
.venv/bin/python src/run_experiment.py evaluate --method L-U --seed 42 --run-id example-L-U-s42-eval --checkpoint checkpoints/example-L-U-s42
python -m unittest discover -s tests -v
```

Methods: `L-U` uniform LoRA; `L-A` attention-heavy; `L-M` MLP-heavy; `L-L` late-layer-heavy; `Q-U` uniform QLoRA; `A-B` sequential bottleneck adapter. All LoRA budgets equal 9,232,384 trainable parameters. The adapter uses 9,249,716 (+0.188%). Outputs are `negative` or `positive`, scored after greedy generation; malformed outputs count as errors. The final checkpoint after two epochs is used for every run.

Training time sums synchronized optimizer-update intervals, excluding model loading, evaluation and checkpoint writing. Memory is the maximum PyTorch allocated/reserved memory over updates. Each method uses one GPU process; external GPU use is sampled every 15 seconds. These timings describe the observed shared-machine run.

## Local artifacts and provenance

- `data/`: frozen examples, ignored by Git.
- `checkpoints/`: trained adapters and tokenizer files, ignored by Git.
- `results/raw/`: per-example predictions, ignored by Git.
- `results/<run-id>/`: run metadata, hashes, training trace, budgets and evaluation summaries.
- `results/<prefix>-queue/`: command exit codes, process output and GPU trace.
- `report/`: report and poster source, populated from completed results.
- `submission/`: created only after final artifacts are checked.

Original course files are retained in `requirement/`. Source hashes capture uncommitted code; no Git commit is implied. The model and data caches reside on the authorized task machine; frozen examples, trained adapters and experimental evidence are to be copied back to the local project before handoff. Data and model files must not be committed or published with the reproducibility code.

## Rebuild results and documents

[REPRODUCING.md](REPRODUCING.md) is the standalone handoff guide, including dependency installation, raw-output requirements, a complete run command and report/poster compilation. After the formal queue completes, use a Python environment containing Matplotlib:

```bash
python src/summarize.py --prefix combined-v2 --manifest configs/combined-v2.json
python src/analyze_cases.py --prefix combined-v2
python src/plot_allocation.py
```

The main table is regenerated by the first command from all raw test predictions, with config/data hashes and run identities checked. The error-analysis script consumes those verified inputs. Its negation/contrast groups are keyword slices, not a linguistic annotation system. Case examples are saved under ignored `local_artifacts/`.

## Third-seed extension

Plan: [notes/next-round-plan.md](notes/next-round-plan.md). Execution: [notes/execution-seed-extension.md](notes/execution-seed-extension.md). Independent checks: [notes/verification-seed-extension.md](notes/verification-seed-extension.md). The original two-seed configuration remains unchanged; `configs/seed-extension.json` adds seed 3407 and `configs/combined-v2.json` maps all 18 runs. Use `python src/reproduce_three_seeds.py --prefix NEW_PREFIX` for a fresh full reproduction; see the standalone guide for setup.
