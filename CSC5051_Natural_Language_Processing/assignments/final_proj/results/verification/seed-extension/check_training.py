"""Independent extension training/evironment checks; no final-test reads."""
import hashlib,json,math,random,re,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3];sys.path.insert(0,str(ROOT/'src'))
from protocol import allocation

def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def versions(path):
    parsed={}
    for line in path.read_text().splitlines():
        if line.strip():
            name,version=line.split('==',1);parsed[re.sub(r'[-_.]+','-',name).lower()]=version
    return parsed
old=versions(ROOT/'results/server-probe-20261129/requirements-frozen.txt');new=versions(ROOT/'results/seed-extension-preflight/requirements-metadata.txt')
assert old==new and len(old)==61
cfg=read(ROOT/'configs/seed-extension.json');checks=[]
for method in sys.argv[1:] or ['L-L']:
    rid=f'seed-extension-v1-{method}-s3407';folder=ROOT/'results'/rid;m=read(folder/'metrics.json');b=read(folder/'budget.json')
    assert (m['method'],m['seed'],m['mode'],m['status'])==(method,3407,'train','complete')
    assert m['config']==cfg and m['config_sha256']==sha(ROOT/'configs/seed-extension.json') and m['data_sha256']==sha(ROOT/'data/frozen.json')
    assert all(sha(ROOT/'src'/name)==h for name,h in m['source_hashes'].items())
    assert [m[k] for k in ['optimizer_steps','examples_seen','training_tokens','response_tokens']]==[626,10000,303166,20000]
    assert m['trainable_parameters']==b['actual_parameters']==(9249716 if method=='A-B' else 9232384)
    if method!='A-B':
        a,mlp=allocation(method,28,9728,31488);assert b['attention_ranks']==a and b['mlp_ranks']==mlp
    logs=[json.loads(x) for x in (folder/'train.jsonl').read_text().splitlines()]
    assert [r['step'] for r in logs]==list(range(1,627)) and [r['epoch'] for r in logs]==[0]*313+[1]*313
    assert all(math.isfinite(r[k]) for r in logs for k in ['loss','lr','seconds'])
    assert logs[-1]['examples']==10000 and logs[-1]['tokens']==303166
    assert math.isclose(sum(r['seconds'] for r in logs),m['train_seconds'],rel_tol=1e-12)
    for epoch in [0,1]:
        order=list(range(5000));random.Random(3407+100000*epoch).shuffle(order)
        assert hashlib.sha256(json.dumps(order).encode()).hexdigest()==read(folder/f'order-epoch{epoch}.json')['sha256']
    files=read(folder/'checkpoint-hashes.json');checkpoint=ROOT/m['checkpoint'];present=checkpoint.is_dir()
    if present:assert all((checkpoint/name).is_file() and sha(checkpoint/name)==h for name,h in files.items())
    checks.append(dict(run=rid,training_evidence='passed',steps=626,examples=10000,nonpadding_tokens=303166,response_tokens=20000,checkpoint_transfer='verified' if present else 'pending; no local checkpoint directory',checkpoint_files=len(files),train_minutes=m['train_seconds']/60))
print(json.dumps(dict(package_versions='61/61 exact match after package-name normalization',runs=checks,scope='training only; no final test read'),indent=2))
