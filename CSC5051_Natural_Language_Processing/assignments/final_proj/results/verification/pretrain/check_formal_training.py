"""Independent completed-training evidence checks; no test-result claim."""
import hashlib,json,math,random,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT/'src'))
from protocol import allocation
runs=sys.argv[1:] or ['A-B-s42','L-L-s42','L-L-s2026','L-U-s2026','Q-U-s42','L-A-s2026']
def read(p):return json.loads(p.read_text())
def sha(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        while b:=f.read(8*1024*1024):h.update(b)
    return h.hexdigest()
cfg=read(ROOT/'configs/experiment.json');ch=sha(ROOT/'configs/experiment.json');dh=sha(ROOT/'data/frozen.json');results=[]
for suffix in runs:
    run='formal-v1-'+suffix;folder=ROOT/'results'/run;m=read(folder/'metrics.json');b=read(folder/'budget.json')
    method,seed=suffix.rsplit('-s',1);seed=int(seed)
    assert (m['method'],m['seed'],m['mode'],m['status'])==(method,seed,'train','complete')
    assert m['config']==cfg and m['config_sha256']==ch and m['data_sha256']==dh
    assert all(sha(ROOT/'src'/name)==h for name,h in m['source_hashes'].items())
    assert [m[k] for k in ['optimizer_steps','examples_seen','training_tokens','response_tokens']]==[626,10000,303166,20000]
    assert m['trainable_parameters']==b['actual_parameters']==(9249716 if method=='A-B' else 9232384)
    if method!='A-B':
        a,mlp=allocation(method,28,9728,31488)
        assert b['attention_ranks']==a and b['mlp_ranks']==mlp and b['expected_parameters']==9232384
    logs=[json.loads(x) for x in (folder/'train.jsonl').read_text().splitlines()]
    assert [r['step'] for r in logs]==list(range(1,627))
    assert all(math.isfinite(r[k]) for r in logs for k in ['loss','lr','seconds'])
    assert all(r['seconds']>0 and r['lr']>0 for r in logs)
    assert logs[-1]['examples']==10000 and logs[-1]['tokens']==303166
    assert math.isclose(sum(r['seconds'] for r in logs),m['train_seconds'],rel_tol=1e-12)
    assert [r['epoch'] for r in logs]==[0]*313+[1]*313
    for epoch in [0,1]:
        order=list(range(5000));random.Random(seed+100000*epoch).shuffle(order)
        assert hashlib.sha256(json.dumps(order).encode()).hexdigest()==read(folder/f'order-epoch{epoch}.json')['sha256']
    files=read(folder/'checkpoint-hashes.json');checkpoint=ROOT/m['checkpoint']
    assert checkpoint==ROOT/'checkpoints'/run
    missing=[name for name in files if not (checkpoint/name).is_file()]
    assert not missing,(run,missing)
    assert all(sha(checkpoint/name)==h for name,h in files.items())
    results.append(dict(run=run,status='training-evidence-passed',checkpoint_files_verified=len(files),optimizer_steps=626,examples_seen=10000,training_tokens=303166,response_tokens=20000,parameters=b['actual_parameters']))
print(json.dumps(dict(scope='completed training and local checkpoint evidence, no final-test assessment',runs=results),indent=2))
