# HW03 · Track B

The experiment uses Qwen2.5-7B-Instruct for three-way classification on the unanimous-annotator subset of Financial PhraseBank. The separate GSM8K tutorial uses Qwen2.5-0.5B. Run from this directory. Hardware and package versions are recorded in results/environment.txt.

## Data and models

Download [FinancialPhraseBank-v1.0.zip](https://huggingface.co/datasets/takala/financial_phrasebank/resolve/main/data/FinancialPhraseBank-v1.0.zip) into data/ and run python src/prepare.py. The source archive includes its license. The script deduplicates and stratifies with seed 42. Fingerprints and class counts are in results/data-splits.txt. Store official Qwen2.5-7B-Instruct and Qwen2.5-0.5B snapshots under models/finance and models/tutorial respectively. No API key is required.

## Execution

Use fresh output directories for each experiment. Commands assume one visible CUDA GPU per process. Independent baseline and adapter jobs can run on different GPUs.

1. Run python src/tutorial.py with the original Ref_code_RSI_Baseline.ipynb present. This executes the supplied GSM8K development rounds. Run python src/tutorial_final.py once after fixing the R3 configuration.
2. Run python src/finance.py dev results/base --model models/finance and python src/finance.py train checkpoints/sft --model models/finance.
3. Run python src/finance.py dev results/sft --adapter checkpoints/sft --model models/finance. Run python src/analyze.py instruction results/sft/predictions.jsonl results/round1. Append the resulting rule to the original instruction, separated by one space.
4. Run python src/finance.py dev results/prompt --adapter checkpoints/sft --model models/finance --instruction "FULL REVISED INSTRUCTION". Run python src/analyze.py calibrate results/prompt/predictions.jsonl results/round2. The bias grid includes zero for the control.
5. Run python src/final.py once. It selects the highest dev macro-F1 (earlier configurations break ties), writes the frozen configuration before inference, and evaluates the hidden split. Keep its output directory for audit.

src/score.py recomputes accuracy, per-class F1, macro-F1 and the confusion counts from a predictions file. Per-example predictions and model weights are local artifacts.
