import json, math, tarfile, re, hashlib
from collections import Counter
from pathlib import Path
root=Path(__file__).resolve().parents[2]
data=root/'data';e=data/'finance-evidence';r=e/'results'
labels=['negative','neutral','positive']
def load(p):return json.loads(p.read_text())
def rows(p):return [json.loads(x) for x in p.read_text().splitlines()]
def recalc(p,partition,cls=0,bias=0):
    batch=rows(p)
    assert len(batch)==200 and [(x['text'],x['label']) for x in batch]==[(x['text'],x['label']) for x in rows(data/(partition+'.jsonl'))]
    counts=Counter()
    for x in batch:
        v=x['logits'].copy();v[cls]+=bias
        assert x['pred']==labels[v.index(max(v))]
        counts[x['label'],x['pred']]+=1
    scored={}
    for k in labels:
        tp=counts[k,k]; fp=sum(counts[o,k] for o in labels if o!=k);fn=sum(counts[k,o] for o in labels if o!=k)
        scored[k]=2*tp/(2*tp+fp+fn)
    acc=sum(counts[k,k] for k in labels)/200
    macro=sum(scored.values())/3
    print(str(p.relative_to(r)),acc,macro)
    return macro,acc,scored,counts
frozen=load(r/'frozen.json');d1=load(r/'round1/decision.json');d2=load(r/'round2/decision.json')
assert d1['target']==Counter(x['label'] for x in rows(r/'sft/predictions.jsonl') if x['pred']!=x['label']).most_common(1)[0][0]
prompt=rows(r/'prompt/predictions.jsonl')
miss=Counter(x['label'] for x in prompt);miss.subtract(x['pred'] for x in prompt)
assert d2['target']==max(labels,key=miss.get)
scores={x:recalc(r/x/'predictions.jsonl','dev')[0] for x in ['base','sft','prompt']}
for k in ['0','0.25','0.5','1.0']:
    p=r/f'round2/bias-{k}.jsonl'
    assert [x['logits'] for x in rows(p)]==[x['logits'] for x in prompt]
    value=recalc(p,'dev',labels.index(d2['target']),float(k))[0]
    assert math.isclose(value,d2['dev_macro_f1'][k]); scores[str(p.relative_to(r))]=value
assert max(scores,key=scores.get)==frozen['dev']=='sft' and frozen['bias']==0
assert math.isclose(scores['sft'],frozen['macro_f1'])
assert rows(r/'final-predictions.jsonl')==rows(r/'test-raw/predictions.jsonl')
macro,acc,classes,counts=recalc(r/'final-predictions.jsonl','test')
reported=load(r/'final-score.json')
assert reported['macro_f1']==macro and reported['accuracy']==acc and reported['class_f1']==classes and reported['confusion']=={'/'.join(k):v for k,v in counts.items() if v}
steps=list(map(int,re.findall(r'^trained (\d+)$',(e/'train.log').read_text(),re.M)))
assert steps==list(range(16,1500,16))+[1500]
print("training groups",len(steps),"examples",steps[-1],"dev minus test points",100*(scores['sft']-macro))
with tarfile.open(data/'finance-evidence.tgz') as t:
    for m in t:
        if m.isfile():assert (e/m.name).read_bytes()==t.extractfile(m).read()
print("archive sha256",hashlib.sha256((data/'finance-evidence.tgz').read_bytes()).hexdigest())
