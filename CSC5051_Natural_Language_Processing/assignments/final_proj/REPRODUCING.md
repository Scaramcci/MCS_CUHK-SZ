# Reproducing the B9 comparison

Question: at a fixed trainable parameter budget, does placing more LoRA capacity in attention, MLP or late layers change SST-2 accuracy? Six configurations use three seeds each; the third seed was added after reviewing the original two-seed results. The experiment uses Qwen2.5-1.5B, 5,000 training examples, 1,000 development examples and all 872 official validation examples as held-out evaluation data.

All 18 formal trainings (six methods × three seeds) and 20 final evaluations are complete. Late-layer LoRA has the highest mean strict accuracy, **95.26 ± 0.46%**, versus **95.18 ± 0.34%** for uniform LoRA, but paired changes are +2, +3 and −3 correct examples. The third seed was added after reviewing the first two; no other training setting changed. The adapter matches uniform LoRA’s mean with **39.8% less observed update time**; QLoRA reaches **94.57 ± 0.29%** with **17.5% less peak allocated memory**. These results support resource trade-offs rather than a stable allocation ranking. Authors and actual contributions remain blank. No publication or school submission has been performed.

## Install and obtain inputs

Run every command from the directory containing this file. Tested training environment: Linux, Python 3.11.18, one RTX A6000 48 GB, NVIDIA driver 570.124.06. The lock uses PyTorch 2.7.1+cu126; a compatible NVIDIA driver is required. Storage must accommodate the base model cache and eighteen small adaptation checkpoints. Each run uses one GPU; the queue runs serially.

```bash
python3.11 -m venv .venv
.venv/bin/python -m pip install --extra-index-url https://download.pytorch.org/whl/cu126 -r results/server-probe-20261129/requirements-frozen.txt
.venv/bin/python -m pip install matplotlib==3.10.8
export TOKENIZERS_PARALLELISM=false OMP_NUM_THREADS=4
.venv/bin/python -c "from huggingface_hub import snapshot_download; snapshot_download('Qwen/Qwen2.5-1.5B', revision='8faed761d45a263340a0528343f099c05c9a4323')"
cp results/data-manifest.json results/data-manifest.reference.json
.venv/bin/python src/run_experiment.py prepare
.venv/bin/python -m unittest discover -s tests -v
```

`prepare` retrieves the pinned SST-2 revision and reconstructs the frozen split. The bundled `results/data-manifest.json` records the original data hash and sample IDs; preserve it as `results/data-manifest.reference.json` before running `prepare`, then compare that copy with the regenerated file. `prepare` writes a new manifest at the original path. Existing data snapshots are not overwritten. Use a new directory for a new full reproduction and retain prior evidence.

## Run and rebuild the table

One command runs eighteen trainings in two batches, evaluates final checkpoints plus two untrained controls, recomputes the table from raw predictions, and generates figures:

```bash
.venv/bin/python src/reproduce_three_seeds.py --prefix reproduction-v2
```

The queue stops at the first failed command and does not retry or silently replace results. Within each batch, final evaluation follows every scheduled training. The initial twelve runs and two controls precede the six seed-3407 runs; no training setting changes after either evaluation. A complete run takes hours, depending on GPU sharing. Smoke checks are separate from formal training:

Fresh training may produce different metrics. The scripts regenerate summaries, tables and figures; report prose and poster text retain the bundled reported findings. Reconcile that text with the new results before presenting a reproduction as an updated report.

```bash
.venv/bin/python src/run_experiment.py smoke --method L-U --seed 42 --run-id smoke-new-L-U
```

When the original run directories and raw predictions are available locally, rebuild the original main table without training:

```bash
.venv/bin/python src/summarize.py --prefix combined-v2 --manifest configs/combined-v2.json
.venv/bin/python src/analyze_cases.py --prefix combined-v2
.venv/bin/python src/plot_allocation.py
```

The code package includes summaries, all 38 run metrics/budgets, eighteen training traces and checkpoint/order hashes, and the queue plan and command/exit events under `results/formal-v1-*` and `results/seed-extension-v1-*`. These records allow inspection of the reported costs and execution history without retraining. It does **not** include the SST-2 texts, base-model cache, trained weights or raw per-example predictions. Recomputing per-example accuracy requires regenerating those inputs with the full command above. Data, checkpoints and raw predictions are retained locally by the project team. No checkpoint download URL is claimed.

Individual checkpoint evaluation:

```bash
.venv/bin/python src/run_experiment.py evaluate --method L-U --seed 42 --run-id replay-L-U-s42 --checkpoint checkpoints/formal-v1-L-U-s42
```

A new run ID prevents overwriting previous evidence. Methods are L-U (uniform), L-A (attention-heavy), L-M (MLP-heavy), L-L (late layers), Q-U (uniform NF4 QLoRA), and A-B (post-FFN sequential bottleneck). All LoRA variants have 9,232,384 trainable parameters; A-B has 9,249,716. All other shared settings and pinned model/data revisions are in `configs/experiment.json`.

## Build report and poster

A TeX installation with `latexmk`, pdfLaTeX, TikZ, booktabs, natbib and the other source-declared standard packages is needed. The course report style is included. The poster source preserves the sample's A2 portrait dimensions, logo, purple header/footer, gold section bars and two-column structure, with blocks adapted to this experiment.

```bash
cd report
latexmk -pdf -interaction=nonstopmode -halt-on-error report.tex
latexmk -pdf -interaction=nonstopmode -halt-on-error poster.tex
```

Report figures require Matplotlib. The separately recorded `configs/report-requirements.txt` describes the original Python 3.14 figure/PDF-inspection environment; it is not the training lock. PyMuPDF is used for local PDF inspection, not for training.

## Interpretation and integrity

Accuracy includes malformed generations as errors. Mean and sample standard deviation use the three raw seed scores. Training time excludes loading, evaluation and saving; peak allocated and reserved CUDA memory are retained. Shared GPU timing is observational. Exact normalized duplicate removal does not establish sentence-family separation. Scripts retain source/config/data hashes, commands and exit statuses. The summary script rejects incomplete or mismatched runs and recomputes every accuracy from raw outputs.

This is a local reproducibility candidate. Publication of a public GitHub repository and completion of member identity/contribution fields remain team actions. No upload or submission is performed by these scripts.

## Offline poster replay

After the raw predictions and frozen data have been generated, replay an actual saved example without a GPU:

```bash
python src/replay_prediction.py --method L-U --seed 42 --id 0
```

The display explicitly labels this as recorded output, not live inference. Use the success/failure IDs from `local_artifacts/cases.json` after running `analyze_cases.py` to reproduce the examples discussed in the presentation.

The separate, explicitly post-hoc output-format diagnostic for the original combined evidence can be rebuilt with the command below. After the full `reproduction-v2` run above, use `--prefix reproduction-v2` instead. The replay command resolves the current summary automatically.

```bash
python src/analyze_format.py --prefix combined-v2
```

This accepts a first label word even if text continues, and does not replace the frozen strict metric.

## Extending the existing two-seed experiment

With the original formal-v1 inputs retained, the authorized incremental command is:

```bash
.venv/bin/python src/run_queue.py --prefix seed-extension-v1 --config configs/seed-extension.json --skip-base
.venv/bin/python src/summarize.py --prefix combined-v2 --manifest configs/combined-v2.json
.venv/bin/python src/analyze_cases.py --prefix combined-v2
.venv/bin/python src/analyze_format.py --prefix combined-v2
```

Do not rerun this queue if its outputs already exist. The manifest explicitly maps seeds 42 and 2026 to the original runs and seed 3407 to the extension. The aggregator checks each run against its own frozen config and permits only the seed-list difference between configurations. Base controls are reused. No aliasing or copying of old results into invented run IDs is required. The original two-seed summary is retained locally under `results/seed-extension-history/summary-two-seeds/`.
