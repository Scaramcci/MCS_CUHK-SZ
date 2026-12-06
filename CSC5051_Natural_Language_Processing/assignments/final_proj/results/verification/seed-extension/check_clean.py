import hashlib,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3];folder=Path(__file__).parent/'clean'
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
events=[json.loads(x) for x in (folder/'events.jsonl').read_text().splitlines()];assert len(events)==3 and all(e['exit_code']==0 for e in events)
comparisons=[]
for method in ['L-U','Q-U','A-B']:
    clean='clean-'+method+'-s3407';formal='seed-extension-v1-'+method+'-s3407-eval'
    raw=folder/f'results/raw/{clean}/test.json';original=ROOT/f'results/raw/{formal}/test.json'
    assert read(raw)==read(original) and sha(raw)==sha(original)
    m=read(folder/f'results/{clean}/metrics.json');old=read(ROOT/f'results/{formal}/metrics.json')
    assert m['status']=='complete' and m['mode']=='evaluate'
    for key in ['packages','config','config_sha256','data_sha256','method','seed']:assert m[key]==old[key]
    for key in ['n','correct','invalid','accuracy','predictions_sha256']:assert m['test'][key]==old['test'][key]
    comparisons.append(dict(method=method,seed=3407,n=m['test']['n'],correct=m['test']['correct'],raw_records_identical=True,predictions_sha256=sha(raw)))
manifest={str(p.relative_to(folder)):sha(p) for p in sorted(folder.rglob('*')) if p.is_file() and p.name not in ['files-sha256.json','comparison.txt']};(folder/'files-sha256.json').write_text(json.dumps(manifest,indent=2)+'\n')
print(json.dumps(dict(status='passed',environment=read(folder/'environment.json'),comparisons=comparisons,scope='independent checkpoint evaluation; no retraining'),indent=2))
