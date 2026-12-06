"""Sequential, fail-fast queue. Never retries or overwrites an existing run."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import random
import subprocess
import sys
from datetime import datetime, timezone


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--prefix', required=True)
    parser.add_argument('--skip-base', action='store_true')
    parser.add_argument('--config', default='configs/experiment.json')
    args = parser.parse_args()
    if Path(args.prefix).name != args.prefix:
        parser.error('prefix must be a simple name')
    cfg = json.loads(Path(args.config).read_text())
    queue = [(method, seed) for seed in cfg['seeds'] for method in cfg['methods']]
    random.Random(5051).shuffle(queue)
    folder = Path('results') / (args.prefix + '-queue')
    folder.mkdir(parents=True, exist_ok=False)
    (folder/'plan.json').write_text(json.dumps(dict(order=queue, config=args.config,
        config_sha256=hashlib.sha256(Path(args.config).read_bytes()).hexdigest()), indent=2))
    monitor_out = open(folder/'gpu.csv', 'x')
    monitor = subprocess.Popen(['nvidia-smi', '--query-gpu=timestamp,name,utilization.gpu,memory.used,power.draw',
                                '--format=csv', '-l', '15'], stdout=monitor_out, stderr=subprocess.STDOUT)
    def launch(command, method, seed, checkpoint=None):
        run_id = f'{args.prefix}-{method}-s{seed}' + ('-eval' if command == 'evaluate' else '')
        cmd = [sys.executable, 'src/run_experiment.py', command, '--config', args.config,
               '--method', method, '--seed', str(seed), '--run-id', run_id]
        if checkpoint: cmd += ['--checkpoint', checkpoint]
        started = datetime.now(timezone.utc).isoformat()
        print(json.dumps(dict(event='start', run=run_id, utc=started)), flush=True)
        with open(folder/(run_id+'.stdout.txt'), 'x') as output:
            result = subprocess.run(cmd, stdout=output, stderr=subprocess.STDOUT)
        event = dict(command=cmd, started_utc=started, finished_utc=datetime.now(timezone.utc).isoformat(),
                     exit_code=result.returncode, run=run_id)
        with open(folder/'events.jsonl', 'a') as log: log.write(json.dumps(event)+'\n')
        print(json.dumps(event), flush=True)
        if result.returncode: raise SystemExit(result.returncode)
        return run_id
    try:
        # Final-test evaluation is delayed until every prespecified training run completes.
        for method, seed in queue: launch('train', method, seed)
        for method, seed in queue:
            launch('evaluate', method, seed, f'checkpoints/{args.prefix}-{method}-s{seed}')
        if not args.skip_base:
            for method in ('BASE', 'BASE-Q'): launch('evaluate', method, 42)
    finally:
        monitor.terminate()
        monitor.wait(timeout=15)
        monitor_out.close()


if __name__ == '__main__':
    main()
