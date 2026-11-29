#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "${BASH_SOURCE[0]}")"
run_dir="../results/chinese-qa-$(date +%Y%m%d-%H%M%S)-$$"
mkdir -p -- "$run_dir"
for pass in 1 2 3; do
  xelatex -interaction=nonstopmode -halt-on-error -output-directory="$run_dir" main.tex > "$run_dir/compile-pass${pass}.txt" 2>&1
done
cp -- "$run_dir/main.pdf" 'CSC5010_考试范围内作业中文题解.pdf'
python3 - "$run_dir" <<'PY'
from pathlib import Path
import hashlib,json,subprocess,sys
run=Path(sys.argv[1])
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
inputs=sorted(Path('../../assignments').glob('hw*/requirements/*.pdf'))
record={'executor':'root Codex session','status':'compiled; author self-check, independent review recorded separately','command':'bash build.sh; 3 XeLaTeX passes','exit_status':0,'compiler':subprocess.check_output(['xelatex','--version'],text=True).splitlines()[0],'sources':{str(p):sha(p) for p in [Path('main.tex'),Path('build.sh'),*sorted(Path('chapters').glob('*.tex')),*sorted(Path('figures').glob('*')),*inputs]},'output':'CSC5010_考试范围内作业中文题解.pdf','pdf_sha256':sha(Path('CSC5010_考试范围内作业中文题解.pdf'))}
(run/'build-record.json').write_text(json.dumps(record,ensure_ascii=False,indent=2)+'\n')
print('PDF:',record['output']); print('Build record:',run/'build-record.json')
PY
