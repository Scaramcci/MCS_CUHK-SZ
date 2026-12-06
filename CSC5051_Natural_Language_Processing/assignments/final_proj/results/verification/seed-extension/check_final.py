"""Independent real three-seed scoring; no production scorer imports."""
import hashlib,json,math,re
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def parse(t):
    m=re.fullmatch('(negative|positive)[.!]?',t.strip().lower());return None if m is None else int(m.group(1)=='positive')
data=read(ROOT/'data/frozen.json')['test'];s=read(ROOT/'results/summary/summary.json');manifest=read(ROOT/'configs/combined-v2.json');cfg=read(ROOT/'configs/experiment.json');extension=read(ROOT/'configs/seed-extension.json')
assert s['seeds']==[42,2026,3407] and len(manifest['runs'])==18
mapping={(r['method'],r['seed']):r for r in manifest['runs']};assert len(mapping)==18
raws={};scores={};rows=[];timings={}
for method in cfg['methods']:
    row=next(r for r in s['methods'] if r['method']==method);assert [r['seed'] for r in row['runs']]==[42,2026,3407]
    for r in row['runs']:
        e=mapping[(method,r['seed'])];run=f"{e['prefix']}-{method}-s{r['seed']}";assert r['run']==run
        train=read(ROOT/f'results/{run}/metrics.json');ev=read(ROOT/f'results/{run}-eval/metrics.json');rp=ROOT/f'results/raw/{run}-eval/test.json';raw=read(rp)
        expected=extension if r['seed']==3407 else cfg
        for meta,mode in [(train,'train'),(ev,'evaluate')]:
            assert meta['status']=='complete' and meta['method']==method and meta['seed']==r['seed'] and meta['mode']==mode
            assert meta['config']==expected and meta['config_sha256']==sha(ROOT/e['config']) and meta['data_sha256']==sha(ROOT/'data/frozen.json')
            for name in ['protocol.py','run_experiment.py']:assert meta['source_hashes'][name]==sha(ROOT/'src'/name)
        assert [train[k] for k in ['optimizer_steps','examples_seen','training_tokens','response_tokens']]==[626,10000,303166,20000]
        assert ev['evaluated_checkpoint']==train['checkpoint']==f'checkpoints/{run}'
        assert len(raw)==872 and len({x['id'] for x in raw})==872
        for x,g in zip(raw,data):assert x['id']==g['id'] and x['gold']==g['label'] and x['prediction']==parse(x['output'])
        correct=sum(parse(x['output'])==g['label'] for x,g in zip(raw,data));invalid=sum(parse(x['output']) is None for x in raw);acc=100*correct/872
        assert ev['test']['n']==872 and ev['test']['correct']==correct and ev['test']['invalid']==invalid and ev['test']['accuracy']==correct/872 and ev['test']['predictions_sha256']==sha(rp)
        assert r['n']==872 and r['correct']==correct and r['invalid']==invalid and math.isclose(r['accuracy'],acc,abs_tol=1e-12)
        raws[(method,r['seed'])]=raw;scores[(method,r['seed'])]=acc;timings[(method,r['seed'])]=train['train_seconds']/60
    vals=[scores[(method,seed)] for seed in s['seeds']];avg=sum(vals)/3;sd=math.sqrt(sum((x-avg)**2 for x in vals)/2)
    assert math.isclose(row['accuracy_mean'],avg,abs_tol=1e-12) and math.isclose(row['accuracy_sd'],sd,abs_tol=1e-12)
    assert math.isclose(row['time_mean_minutes'],sum(timings[(method,seed)] for seed in s['seeds'])/3,abs_tol=1e-12)
    batch=next(x for x in s['timing_by_batch'] if x['method']==method)
    assert math.isclose(batch['initial_mean_minutes'],(timings[(method,42)]+timings[(method,2026)])/2,abs_tol=1e-12) and math.isclose(batch['extension_minutes'],timings[(method,3407)],abs_tol=1e-12)
    rows.append(dict(method=method,accuracies=vals,mean=avg,sample_sd=sd))
for base in s['base']:
    raw=read(ROOT/f"results/raw/{base['run']}/test.json");assert len(raw)==872
    for x,g in zip(raw,data):assert x['id']==g['id'] and x['gold']==g['label'] and x['prediction']==parse(x['output'])
    assert base['correct']==sum(x['prediction']==x['gold'] for x in raw) and base['invalid']==sum(x['prediction'] is None for x in raw)
    raws[(base['method'],42)]=raw
for path,h in s['inputs_sha256'].items():assert sha(ROOT/path)==h
for prefix,traincount in [('formal-v1',12),('seed-extension-v1',6)]:
    events=[json.loads(x) for x in (ROOT/f'results/{prefix}-queue/events.jsonl').read_text().splitlines()]
    assert len(events)==(26 if traincount==12 else 12) and all(e['exit_code']==0 for e in events)
    assert all(e['command'][2]=='train' for e in events[:traincount]) and all(e['command'][2]=='evaluate' for e in events[traincount:])
    assert max(e['finished_utc'] for e in events[:traincount])<min(e['started_utc'] for e in events[traincount:])
analysis=read(ROOT/'results/summary/error-analysis.json')
assert len(analysis['paired_comparisons'])==15
for p in analysis['paired_comparisons']:
    a=raws[('L-U',p['seed'])];b=raws[(p['method'],p['seed'])]
    gain=sum(x['prediction']!=g['label'] and y['prediction']==g['label'] for x,y,g in zip(a,b,data));loss=sum(x['prediction']==g['label'] and y['prediction']!=g['label'] for x,y,g in zip(a,b,data))
    assert p['gained']==gain and p['lost']==loss and p['net_percentage_points']==100*(gain-loss)/872
for sl in analysis['slices']:
    words={'negation':['not',"n't",'never','no'],'contrast':['but','although','however']}
    inds=[i for i,r in enumerate(data) if sl['slice']=='all' or any(w in r['text'].lower().split() for w in words[sl['slice']])]
    assert sl['n']==len(inds) and sl['correct_by_seed']==[sum(raws[(sl['method'],seed)][i]['prediction']==data[i]['label'] for i in inds) for seed in s['seeds']]
fmt=read(ROOT/'results/summary/format-diagnostic.json');assert len(fmt['results'])==20
for row in fmt['results']:
    raw=raws[(row['method'],row['seed'])];preds=[]
    for r in raw:
        m=re.match(r'^(negative|positive)\b',r['output'].strip().lower());preds.append(None if m is None else int(m.group(1)=='positive'))
    assert row['prefix_correct']==sum(p==r['gold'] for p,r in zip(preds,raw)) and row['prefix_invalid']==sum(p is None for p in preds)
    if row['method'] in cfg['methods']:assert preds==[r['prediction'] for r in raw]
print(json.dumps(dict(status='passed',adapted_runs=18,total_test_outputs=20,prediction_records=17440,all_summary_input_hashes_verified=True,per_batch_training_precedes_evaluation=True,statistics=rows,paired_slices_format_verified=True),indent=2))
