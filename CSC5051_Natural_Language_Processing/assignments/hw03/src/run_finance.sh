#!/usr/bin/env bash
set -eu
python src/finance.py dev results/base --model models/finance
python src/finance.py train checkpoints/sft --model models/finance
python src/finance.py dev results/sft --model models/finance --adapter checkpoints/sft
python src/analyze.py instruction results/sft/predictions.jsonl results/round1
rule=$(python -c 'import json; print(json.load(open("results/round1/decision.json"))["rule"])')
instruction="Classify this financial news from an investor's perspective. Answer with exactly one label: negative, neutral, or positive. $rule"
python src/finance.py dev results/prompt --model models/finance --adapter checkpoints/sft --instruction "$instruction"
python src/analyze.py calibrate results/prompt/predictions.jsonl results/round2
python src/final.py
