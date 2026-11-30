"""Independent scoring/statistics from actual final predictions, no production scorer imports."""
import hashlib,json,math,re,statistics,subprocess,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def label(text):
    match=re.fullmatch('(positive|negative)[.!]?',text.strip().lower())
    return None if match is None else int(match.group(1)=='positive')
cfg=read(ROOT/'configs/experiment.json');data=read(ROOT/'data/frozen.json')['test'];summary=read(ROOT/'results/summary/summary.json');computed={};records={}
for method in cfg['methods']+['BASE','BASE-Q']:
    for seed in (cfg['seeds'] if method in cfg['methods'] else [42]):
        run=f'formal-v1-{method}-s{seed}-eval';mp=ROOT/'results'/run/'metrics.json';rp=ROOT/'results/raw'/run/'test.json';meta=read(mp);raw=read(rp)
        assert meta['status']=='complete' and meta['mode']=='evaluate' and meta['method']==method and meta['seed']==seed
        assert meta['config']==cfg and meta['config_sha256']==sha(ROOT/'configs/experiment.json') and meta['data_sha256']==sha(ROOT/'data/frozen.json')
        assert len(raw)==872 and len({r['id'] for r in raw})==872
        for gold,r in zip(data,raw):assert gold['id']==r['id'] and gold['label']==r['gold'] and r['prediction']==label(r['output'])
        n=len(raw);correct=sum(label(r['output'])==g['label'] for r,g in zip(raw,data));invalid=sum(label(r['output']) is None for r in raw)
        assert meta['test']['n']==n and meta['test']['correct']==correct and meta['test']['invalid']==invalid and meta['test']['accuracy']==correct/n and meta['test']['predictions_sha256']==sha(rp)
        for p in [mp,rp]:assert summary['inputs_sha256'][str(p.relative_to(ROOT))]==sha(p)
        if method in cfg['methods']:assert meta['evaluated_checkpoint']==f'checkpoints/formal-v1-{method}-s{seed}'
        else:assert meta['evaluated_checkpoint'] is None
        computed[(method,seed)]=dict(correct=correct,n=n,invalid=invalid,accuracy=correct/n*100);records[(method,seed)]=raw
rows=[]
for method in cfg['methods']:
    x=[computed[(method,s)]['accuracy'] for s in cfg['seeds']];avg=sum(x)/2;sd=math.sqrt(sum((v-avg)**2 for v in x))
    reported=next(r for r in summary['methods'] if r['method']==method)
    assert math.isclose(avg,reported['accuracy_mean'],abs_tol=1e-12) and math.isclose(sd,reported['accuracy_sd'],abs_tol=1e-12)
    for r in reported['runs']:
        actual=computed[(method,r['seed'])]
        assert all(r[k]==actual[k] for k in ['correct','n','invalid']) and math.isclose(r['accuracy'],actual['accuracy'],abs_tol=1e-12)
    rows.append(dict(method=method,seed42=x[0],seed2026=x[1],mean=avg,sample_sd=sd))
for row in summary['base']:assert all(row[k]==computed[(row['method'],42)][k] for k in ['correct','n','invalid']) and math.isclose(row['accuracy'],computed[(row['method'],42)]['accuracy'],abs_tol=1e-12)
events=[json.loads(x) for x in (ROOT/'results/formal-v1-queue/events.jsonl').read_text().splitlines()]
assert len(events)==26 and all(e['exit_code']==0 for e in events)
assert all(e['command'][2]=='train' for e in events[:12]) and all(e['command'][2]=='evaluate' for e in events[12:])
assert max(e['finished_utc'] for e in events[:12])<min(e['started_utc'] for e in events[12:])
analysis=read(ROOT/'results/summary/error-analysis.json')
for pair in analysis['paired_comparisons']:
    a=records[('L-U',pair['seed'])];b=records[(pair['method'],pair['seed'])]
    gain=sum(x['prediction']!=g['label'] and y['prediction']==g['label'] for x,y,g in zip(a,b,data));loss=sum(x['prediction']==g['label'] and y['prediction']!=g['label'] for x,y,g in zip(a,b,data))
    assert pair['gained']==gain and pair['lost']==loss and pair['net_percentage_points']==100*(gain-loss)/872
for sl in analysis['slices']:
    name=sl['slice'];words={'negation':['not',"n't",'never','no'],'contrast':['but','although','however']}
    indexes=[i for i,r in enumerate(data) if name=='all' or any(w in r['text'].lower().split() for w in words[name])]
    assert sl['n']==len(indexes)
    assert sl['correct_by_seed']==[sum(records[(sl['method'],s)][i]['prediction']==data[i]['label'] for i in indexes) for s in cfg['seeds']]
replay=subprocess.run([sys.executable,'src/replay_prediction.py','--id',str(data[0]['id'])],cwd=ROOT,capture_output=True,text=True)
assert replay.returncode==0 and 'not live inference' in replay.stdout
assert 'Correct: '+str(records[('L-U',42)][0]['prediction']==data[0]['label']) in replay.stdout
print(json.dumps(dict(status='passed',evaluations=14,raw_prediction_rows=14*872,queue_events=26,training_all_precedes_testing=True,methods=rows,baselines=summary['base'],paired_and_slice_counts_verified=True,replay_exit_code=0,replay_stdout_sha256=hashlib.sha256(replay.stdout.encode()).hexdigest()),indent=2))
