"""Full three-seed reproduction in two batches; never replaces existing runs."""
import argparse
import json
from pathlib import Path
import subprocess
import sys


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--prefix',required=True)
    args=parser.parse_args()
    if Path(args.prefix).name!=args.prefix:
        parser.error('prefix must be a simple name')
    cfg=json.loads(Path('configs/experiment.json').read_text())
    first=args.prefix+'-initial';extra=args.prefix+'-extension'
    manifest_path=Path('configs')/(args.prefix+'-manifest.json')
    if manifest_path.exists(): raise FileExistsError(manifest_path)
    if any((Path('results')/(p+'-queue')).exists() for p in (first,extra)):
        raise FileExistsError('Choose a fresh prefix')
    manifest={'seeds':[42,2026,3407],'base_prefix':first,'runs':[
        {'method':method,'seed':seed,'prefix':extra if seed==3407 else first,
         'config':'configs/seed-extension.json' if seed==3407 else 'configs/experiment.json'}
        for method in cfg['methods'] for seed in [42,2026,3407]]}
    manifest_path.write_text(json.dumps(manifest,indent=2)+'\n')
    def run(*args):subprocess.run([sys.executable,*args],check=True)
    run('src/run_queue.py','--prefix',first)
    run('src/run_queue.py','--prefix',extra,'--config','configs/seed-extension.json','--skip-base')
    run('src/summarize.py','--prefix',args.prefix,'--manifest',str(manifest_path))
    run('src/analyze_cases.py','--prefix',args.prefix)
    run('src/analyze_format.py','--prefix',args.prefix)
    run('src/plot_allocation.py')


if __name__=='__main__':main()
