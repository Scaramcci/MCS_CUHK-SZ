import hashlib,json
from pathlib import Path
root=Path(__file__).resolve().parents[3];folder=root/'results/verification/clean-eval-v1'
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
events=[json.loads(x) for x in (folder/'events.jsonl').read_text().splitlines()];assert len(events)==3 and all(x['exit_code']==0 for x in events)
comparisons=[]
for method in ['L-U','Q-U','A-B']:
    name='clean-'+method+'-s42';original='formal-v1-'+method+'-s42-eval'
    raw=folder/'results/raw'/name/'test.json';formal=root/'results/raw'/original/'test.json'
    m=read(folder/'results'/name/'metrics.json');old=read(root/'results'/original/'metrics.json')
    assert read(raw)==read(formal) and sha(raw)==sha(formal)
    assert m['status']=='complete' and m['mode']=='evaluate' and m['packages']==old['packages']
    assert m['config']==old['config'] and m['data_sha256']==old['data_sha256']
    for key in ['n','correct','accuracy','invalid','predictions_sha256']:assert m['test'][key]==old['test'][key]
    comparisons.append(dict(method=method,seed=42,rows=872,all_raw_records_identical=True,predictions_sha256=sha(raw),correct=m['test']['correct']))
manifest={str(p.relative_to(folder)):sha(p) for p in sorted(folder.rglob('*')) if p.is_file() and p.name not in ['files-sha256.json','comparison.txt']}
(folder/'files-sha256.json').write_text(json.dumps(manifest,indent=2)+'\n')
print(json.dumps(dict(status='passed independent clean-environment evaluation replay',environment=read(folder/'environment.json'),comparisons=comparisons),indent=2))
