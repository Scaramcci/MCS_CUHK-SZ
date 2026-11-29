"""Recompute returned GPU smoke evidence; does not launch GPU jobs."""
import hashlib,json,math,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
def read(p):return json.loads(p.read_text())
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
sys.path.insert(0,str(ROOT/'src'))
from protocol import allocation,parse_label
methods=sys.argv[1:] or ['L-U','L-A','L-M','L-L','Q-U']
data=read(ROOT/'data/frozen.json');cfg=read(ROOT/'configs/experiment.json');summaries=[]
for method in methods:
    run='smoke-v1-'+method;folder=ROOT/'results'/run;raw=ROOT/'results/raw'/run
    m=read(folder/'metrics.json');b=read(folder/'budget.json')
    assert m['status']=='complete' and m['mode']=='smoke' and m['method']==method
    assert m['config']==cfg and m['config_sha256']==digest(ROOT/'configs/experiment.json')
    assert m['data_sha256']==digest(ROOT/'data/frozen.json')
    assert all(digest(ROOT/'src'/name)==value for name,value in m['source_hashes'].items())
    assert m['optimizer_steps']==2 and m['examples_seen']==32 and m['training_tokens']==950 and m['response_tokens']==64
    assert math.isfinite(m['train_seconds']) and m['train_seconds']>0
    assert 0<m['peak_allocated_gib']<=m['peak_reserved_gib']<48
    assert m['trainable_parameters']==b['actual_parameters']
    if method!='A-B':
        a,mlp=allocation(method,28,9728,31488)
        assert b['attention_ranks']==a and b['mlp_ranks']==mlp
        assert b['actual_parameters']==b['expected_parameters']==b['target_parameters']==9232384
        assert len(b['rank_pattern'])==196
    else:assert abs(b['actual_parameters']-b['target_parameters'])/b['target_parameters']<.01
    original=read(raw/'dev-epoch1.json');reload=read(raw/'reload.json');metric=read(folder/'dev-epoch1.json')
    assert original==reload and len(original)==16
    assert metric['predictions_sha256']==digest(raw/'dev-epoch1.json')
    assert [r['id'] for r in original]==[r['id'] for r in data['dev'][:16]]
    assert [r['gold'] for r in original]==[r['label'] for r in data['dev'][:16]]
    assert all(r['prediction']==parse_label(r['output']) for r in original)
    correct=sum(r['prediction']==r['gold'] for r in original)
    assert metric['n']==16 and metric['correct']==correct and metric['accuracy']==correct/16
    assert metric['invalid']==sum(r['prediction'] is None for r in original)
    log=[json.loads(s) for s in (folder/'train.jsonl').read_text().splitlines()]
    assert [r['step'] for r in log]==[1,2] and all(math.isfinite(r['loss']) for r in log)
    assert log[-1]['tokens']==m['training_tokens'] and log[-1]['examples']==m['examples_seen']
    assert not (raw/'test.json').exists()
    summaries.append(dict(method=method,parameters=b['actual_parameters'],dev_correct=correct,dev_n=16,train_seconds=m['train_seconds'],peak_allocated_gib=m['peak_allocated_gib'],reload_equal=True))
print(json.dumps(dict(checks='passed',scope='independent recomputation of returned smoke evidence; GPU execution performed by Implementer',runs=summaries),indent=2))
