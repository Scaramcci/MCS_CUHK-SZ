"""Replay a recorded final-test prediction; no new model inference or training."""
import argparse
import hashlib
import json
from pathlib import Path


def read(path):return json.loads(Path(path).read_text())

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--prefix',default=None)
    p.add_argument('--method',default='L-U',choices=['L-U','L-A','L-M','L-L','Q-U','A-B'])
    p.add_argument('--seed',type=int,default=42,choices=[42,2026,3407])
    p.add_argument('--id',type=int,required=True,help='Official SST-2 validation idx')
    a=p.parse_args()
    summary=read('results/summary/summary.json')
    if a.prefix is not None: assert summary['prefix']==a.prefix
    run=next(r['run'] for m in summary['methods'] if m['method']==a.method for r in m['runs'] if r['seed']==a.seed)+'-eval'
    path=f'results/raw/{run}/test.json'
    assert hashlib.sha256(Path(path).read_bytes()).hexdigest()==summary['inputs_sha256'][path]
    metapath=f'results/{run}/metrics.json'
    assert hashlib.sha256(Path(metapath).read_bytes()).hexdigest()==summary['inputs_sha256'][metapath]
    meta=read(metapath)
    assert hashlib.sha256(Path('data/frozen.json').read_bytes()).hexdigest()==meta['data_sha256']
    row=next(r for r in read('data/frozen.json')['test'] if r['id']==a.id)
    pred=next(r for r in read(path) if r['id']==a.id)
    labels={0:'negative',1:'positive',None:'invalid output'}
    print('Recorded final-test prediction (not live inference)')
    print(f"Method: {a.method}; seed: {a.seed}; example: {a.id}")
    print('Review:',row['text'])
    print('Gold:',labels[row['label']])
    print('Model output:',repr(pred['output']))
    print('Scored label:',labels[pred['prediction']])
    print('Correct:',pred['prediction']==row['label'])


if __name__=='__main__':main()
