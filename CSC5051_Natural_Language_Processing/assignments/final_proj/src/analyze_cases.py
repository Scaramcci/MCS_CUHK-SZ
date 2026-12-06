"""Deterministic descriptive error analysis from completed final-test predictions."""
import argparse
import json
import hashlib
from pathlib import Path
from protocol import normalize_text

def read(p):return json.loads(Path(p).read_text())

def main():
    p=argparse.ArgumentParser();p.add_argument('--prefix',default='formal-v1');a=p.parse_args()
    cfg=read('configs/experiment.json');data=read('data/frozen.json')['test']
    summary=read('results/summary/summary.json')
    assert summary['prefix']==a.prefix
    def checked(path):
        assert hashlib.sha256(Path(path).read_bytes()).hexdigest()==summary['inputs_sha256'][path]
        return read(path)
    methods=cfg['methods'];seeds=summary.get('seeds',cfg['seeds'])
    run_map={(m['method'],r['seed']):r['run'] for m in summary['methods'] for r in m['runs']}
    predictions={}
    for m in methods:
        for seed in seeds:
            run=run_map[(m,seed)]+'-eval'
            meta=checked(f'results/{run}/metrics.json');assert meta['status']=='complete'
            assert {k:v for k,v in meta['config'].items() if k!='seeds'}=={k:v for k,v in cfg.items() if k!='seeds'}
            assert meta['data_sha256']==hashlib.sha256(Path('data/frozen.json').read_bytes()).hexdigest()
            raw=checked(f'results/raw/{run}/test.json');assert len(raw)==len(data)
            assert len({r['id'] for r in raw})==len(raw)
            predictions[(m,seed)]={r['id']:r for r in raw}
    comparisons=[]
    for m in methods[1:]:
        for seed in seeds:
            base=predictions[('L-U',seed)];other=predictions[(m,seed)]
            gain=[r['id'] for r in data if other[r['id']]['prediction']==r['label'] and base[r['id']]['prediction']!=r['label']]
            loss=[r['id'] for r in data if other[r['id']]['prediction']!=r['label'] and base[r['id']]['prediction']==r['label']]
            comparisons.append(dict(method=m,seed=seed,gained=len(gain),lost=len(loss),net_percentage_points=100*(len(gain)-len(loss))/len(data)))
    categories={
        'negation':lambda x:any(w in normalize_text(x).split() for w in ['not',"n't",'never','no']),
        'contrast':lambda x:any(w in normalize_text(x).split() for w in ['but','although','however']),
        'all':lambda x:True,
    }
    slices=[]
    for name,predicate in categories.items():
        subset=[r for r in data if predicate(r['text'])]
        for m in methods:
            counts=[sum(predictions[(m,s)][r['id']]['prediction']==r['label'] for r in subset) for s in seeds]
            slices.append(dict(slice=name,method=m,n=len(subset),correct_by_seed=counts))
    # Examples illustrate both common errors and allocation disagreements; no best-method selection.
    chosen=[]
    predicates={
        'common_success_seed42':lambda r:all(predictions[(m,42)][r['id']]['prediction']==r['label'] for m in methods),
        'common_error_seed42':lambda r:all(predictions[(m,42)][r['id']]['prediction']!=r['label'] for m in methods),
        'attention_gain_seed42':lambda r:predictions[('L-A',42)][r['id']]['prediction']==r['label'] and predictions[('L-U',42)][r['id']]['prediction']!=r['label'],
        'attention_loss_seed42':lambda r:predictions[('L-A',42)][r['id']]['prediction']!=r['label'] and predictions[('L-U',42)][r['id']]['prediction']==r['label'],
    }
    for name,predicate in predicates.items():
        matches=sorted((r for r in data if predicate(r)),key=lambda r:r['id'])
        if matches:
            r=matches[0];chosen.append(dict(category=name,**r,predictions={m:predictions[(m,42)][r['id']]['output'] for m in methods}))
    out=Path('results/summary');out.mkdir(exist_ok=True)
    (out/'error-analysis.json').write_text(json.dumps(dict(paired_comparisons=comparisons,slices=slices),indent=2)+'\n')
    # Text examples are dataset content and remain in ignored local artifacts.
    target=Path('local_artifacts');target.mkdir(exist_ok=True)
    (target/'cases.json').write_text(json.dumps(chosen,indent=2)+'\n')
    print(json.dumps(comparisons,indent=2))

if __name__=='__main__':main()
