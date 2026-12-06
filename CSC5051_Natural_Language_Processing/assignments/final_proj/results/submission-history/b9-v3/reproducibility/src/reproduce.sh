#!/usr/bin/env bash
set -euo pipefail
if [ "$#" -ne 1 ]; then
  echo 'Usage: PYTHON=.venv/bin/python bash src/reproduce.sh UNIQUE_PREFIX' >&2
  exit 2
fi
b9_python="${PYTHON:-python}"
"$b9_python" src/run_queue.py --prefix "$1"
"$b9_python" src/summarize.py --prefix "$1"
"$b9_python" src/analyze_cases.py --prefix "$1"
"$b9_python" src/plot_allocation.py
"$b9_python" src/analyze_format.py --prefix "$1"
