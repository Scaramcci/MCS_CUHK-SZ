#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "${BASH_SOURCE[0]}")"
run_dir="../results/formula-$(date +%Y%m%d-%H%M%S)-$$"
mkdir -p -- "$run_dir"
for pass in 1 2 3; do
 xelatex -interaction=nonstopmode -halt-on-error -output-directory="$run_dir" main.tex > "$run_dir/pass${pass}.txt" 2>&1
done
cp -- "$run_dir/main.pdf" 'CSC5010_解题公式速查.pdf'
python3 - "$run_dir" <<'PY'
import hashlib,json,sys
from pathlib import Path
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
inputs=[Path('main.tex'),Path('build.sh'),*Path('../../assignments').glob('hw*/requirements/*.pdf'),*Path('../../slides/编号复习版').glob('*.pdf')]
Path(sys.argv[1],'build-record.json').write_text(json.dumps({'executor':'root author','command':'bash build.sh; 3 XeLaTeX passes','exit_status':0,'sources':{str(p):sha(p) for p in inputs},'output_sha256':sha(Path('CSC5010_解题公式速查.pdf'))},ensure_ascii=False,indent=2)+'\n')
PY
