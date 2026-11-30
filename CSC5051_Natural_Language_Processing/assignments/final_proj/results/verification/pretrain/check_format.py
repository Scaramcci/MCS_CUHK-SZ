import json,re,math
from pathlib import Path
root=Path(__file__).resolve().parents[3]
r=json.loads((root/'results/summary/format-diagnostic.json').read_text())
verified=[]
for row in r['results']:
    run=f"formal-v1-{row['method']}-s{row['seed']}-eval"
    raw=json.loads((root/'results/raw'/run/'test.json').read_text())
    predictions=[]
    for x in raw:
        words=re.findall(r'\w+',x['output'].strip().lower())
        first=words[0] if words and x['output'].strip().lower().startswith(words[0]) else ''
        predictions.append({'negative':0,'positive':1}.get(first))
    correct=sum(p==x['gold'] for p,x in zip(predictions,raw));invalid=sum(p is None for p in predictions)
    assert row['n']==872 and row['prefix_correct']==correct and row['prefix_invalid']==invalid
    assert math.isclose(row['prefix_accuracy'],100*correct/872,abs_tol=1e-12)
    if row['method'] not in ['BASE','BASE-Q']:assert predictions==[x['prediction'] for x in raw]
    verified.append(dict(method=row['method'],seed=row['seed'],correct=correct,invalid=invalid))
print(json.dumps({'status':'verified post-hoc diagnostic only','results':verified},indent=2))
