# Reproducing the B9 comparison

Question: at a fixed trainable parameter budget, does placing more LoRA capacity in attention, MLP or late layers change SST-2 accuracy? Six configurations use two seeds each. The experiment uses Qwen2.5-1.5B, 5,000 training examples, 1,000 development examples and all 872 official validation examples as held-out evaluation data.

The highest two-seed mean strict accuracy is late-layer LoRA at **95.47 ± 0.41%**, versus 95.18 ± 0.49% for uniform LoRA. The adapter reaches 95.36 ± 0.24% with 39.2% less observed update time; QLoRA reaches 94.72 ± 0.16% with 17.5% less peak allocated memory. `results/summary/summary.json` and `report/report.pdf` contain all measured results. Independent metric checks and three clean-environment checkpoint evaluations passed; full independent retraining was not performed. Authors and actual contributions are intentionally blank for the team to complete.

## Install and obtain inputs

Run every command from the directory containing this file. Tested training environment: Linux, Python 3.11.18, one RTX A6000 48 GB, NVIDIA driver 570.124.06. The lock uses PyTorch 2.7.1+cu126; a compatible NVIDIA driver is required. Storage must accommodate the base model cache and twelve small adaptation checkpoints. Each run uses one GPU; the queue runs serially.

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

One command runs the twelve trainings, evaluates final checkpoints plus two untrained controls, recomputes the table from raw predictions, and generates figures:

```bash
PYTHON=.venv/bin/python bash src/reproduce.sh reproduction-v1
```

The queue stops at the first failed command and does not retry or silently replace results. It evaluates the final test only after all twelve trainings finish. A complete run takes hours, depending on GPU sharing. Smoke checks are separate from formal training:

Fresh training may produce different metrics. The scripts regenerate summaries, tables and figures; report prose and poster text retain the original `formal-v1` findings. Reconcile that text with the new results before presenting a reproduction as an updated report.

```bash
.venv/bin/python src/run_experiment.py smoke --method L-U --seed 42 --run-id smoke-new-L-U
```

When the original run directories and raw predictions are available locally, rebuild the original main table without training:

```bash
.venv/bin/python src/summarize.py --prefix formal-v1
.venv/bin/python src/analyze_cases.py --prefix formal-v1
.venv/bin/python src/plot_allocation.py
```

The code package includes summaries, all 26 run metrics/budgets, twelve training traces and checkpoint/order hashes, and the queue plan and command/exit events under `results/formal-v1-*`. These records allow inspection of the reported costs and execution history without retraining. It does **not** include the SST-2 texts, base-model cache, trained weights or raw per-example predictions. Recomputing per-example accuracy requires regenerating those inputs with the full command above. Data, checkpoints and raw predictions are retained locally by the project team. No checkpoint download URL is claimed.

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

Accuracy includes malformed generations as errors. Mean and sample standard deviation use the two raw seed scores. Training time excludes loading, evaluation and saving; peak allocated and reserved CUDA memory are retained. Shared GPU timing is observational. Exact normalized duplicate removal does not establish sentence-family separation. Scripts retain source/config/data hashes, commands and exit statuses. The summary script rejects incomplete or mismatched runs and recomputes every accuracy from raw outputs.

This is a local reproducibility candidate. Publication of a public GitHub repository and completion of member identity/contribution fields remain team actions. No upload or submission is performed by these scripts.

## Offline poster replay

After the raw predictions and frozen data have been generated, replay an actual saved example without a GPU:

```bash
python src/replay_prediction.py --prefix formal-v1 --method L-U --seed 42 --id 0
```

The display explicitly labels this as recorded output, not live inference. Use the success/failure IDs from `local_artifacts/cases.json` after running `analyze_cases.py` to reproduce the examples discussed in the presentation.

The separate, explicitly post-hoc output-format diagnostic can be rebuilt with:

```bash
python src/analyze_format.py --prefix formal-v1
```

This accepts a first label word even if text continues, and does not replace the frozen strict metric.
