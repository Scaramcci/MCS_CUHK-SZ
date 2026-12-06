"""Assemble an explicit local candidate after results and PDFs exist; never upload."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import zipfile


def main():
    p=argparse.ArgumentParser();p.add_argument('--version',required=True);a=p.parse_args()
    if Path(a.version).name!=a.version:raise ValueError('Simple version required')
    required=['report/report.pdf','report/poster.pdf','report/presentation-script.md','results/summary/summary.json']
    for f in required:
        if not Path(f).is_file():raise FileNotFoundError(f)
    if 'Formal results pending' in Path('report/report.tex').read_text():raise ValueError('Report still pending')
    summary=json.loads(Path('results/summary/summary.json').read_text())
    assert len(summary['methods'])==6 and all(len(m['runs'])==len(summary.get('seeds',[42,2026])) for m in summary['methods'])
    out=Path('submission')/a.version;out.mkdir(parents=True,exist_ok=False)
    files={
        'report/report.pdf':'B9-report.pdf',
        'report/poster.pdf':'B9-poster.pdf',
        'report/presentation-script.md':'B9-presentation-script.md',
    }
    for src,dest in files.items():shutil.copy2(src,out/dest)
    code=out/'reproducibility';code.mkdir()
    for folder in ('src','tests','configs'):
        shutil.copytree(folder,code/folder,ignore=shutil.ignore_patterns('__pycache__','*.pyc'))
    shutil.copy2('REPRODUCING.md',code/'README.md')
    shutil.copy2('REPRODUCING.md',code/'REPRODUCING.md')
    for f in [Path('results/server-probe-20261129/requirements-frozen.txt'),Path('results/data-manifest.json')]:
        (code/f.parent).mkdir(parents=True,exist_ok=True);shutil.copy2(f,code/f)
    shutil.copytree('results/summary',code/'results/summary')
    # Retain auditable run evidence without datasets, predictions or weights.
    evidence = []
    prefixes=set()
    for method in summary['methods']:
        for record in method['runs']:
            run=Path('results')/record['run']
            prefixes.add(record['run'].removesuffix(f"-{method['method']}-s{record['seed']}"))
            evidence.extend(run/name for name in ('metrics.json','budget.json','train.jsonl',
                'order-epoch0.json','order-epoch1.json','checkpoint-hashes.json'))
            evidence.extend(Path(str(run)+'-eval')/name for name in ('metrics.json','budget.json'))
    for control in summary['base']:
        run=control.get('run',f"formal-v1-{control['method']}-s42-eval")
        evidence.extend(Path('results')/run/name for name in ('metrics.json','budget.json'))
    for prefix in prefixes:
        evidence.extend(Path('results')/(prefix+'-queue')/name for name in ('plan.json','events.jsonl'))
    environment=Path('results/seed-extension-preflight/requirements-metadata.txt')
    if environment.exists(): evidence.append(environment)
    for f in evidence:
        (code/f.parent).mkdir(parents=True,exist_ok=True)
        shutil.copy2(f,code/f)
    shutil.copytree('report',code/'report',ignore=shutil.ignore_patterns('*.aux','*.log','*.out','*.bbl','*.blg','*.fdb_latexmk','*.fls','*.synctex.gz'))
    manifest={str(f.relative_to(out)):hashlib.sha256(f.read_bytes()).hexdigest() for f in sorted(out.rglob('*')) if f.is_file()}
    (out/'SHA256SUMS.json').write_text(json.dumps(manifest,indent=2)+'\n')
    archive=out.with_suffix('.zip')
    if archive.exists():raise FileExistsError(archive)
    with zipfile.ZipFile(archive,'x',compression=zipfile.ZIP_DEFLATED) as z:
        for f in sorted(out.rglob('*')):
            if f.is_file():z.write(f,f.relative_to(out))
    print(json.dumps({'candidate':str(out),'archive':str(archive),'archive_sha256':hashlib.sha256(archive.read_bytes()).hexdigest(),'files':len(manifest)},indent=2))


if __name__=='__main__':main()
