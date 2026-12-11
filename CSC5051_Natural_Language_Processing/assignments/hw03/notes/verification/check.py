import hashlib, json, itertools, subprocess, sys, tarfile, tempfile, zipfile
from pathlib import Path
from collections import Counter
from math import isclose
root = Path(__file__).resolve().parents[2]
out = Path(__file__).parent
def sha(path): return hashlib.sha256(path.read_bytes()).hexdigest()
for p in sorted((root/'src').glob('*.py')): print(p.name,sha(p))
data=root/'data'
with zipfile.ZipFile(data/'FinancialPhraseBank-v1.0.zip') as z:
    original={(' '.join(t.split()).casefold(),l) for t,l in (s.rsplit('@',1) for s in z.read('FinancialPhraseBank-v1.0/Sentences_AllAgree.txt').decode('latin1').splitlines())}
seen=set()
for name,n in [('train',1500),('dev',200),('test',200)]:
    p=data/(name+'.jsonl')
    rows=[json.loads(s) for s in p.read_text().splitlines()]
    pairs=[(' '.join(r['text'].split()).casefold(),r['label']) for r in rows]
    texts={t for t,l in pairs}
    assert len(texts)==n==len(rows) and not texts&seen and set(pairs)<=original
    assert sha(p) in (root/'results/data-splits.txt').read_text()
    seen.update(texts)
    print(name,n,Counter(r['label'] for r in rows),'independent source, overlap and fingerprint checks passed')
with tarfile.open(data/'tutorial-evidence.tgz') as tar:
    for stage,acc in [('r0_records',.34),('r1_records',.34),('r3_records',.42),('r3-final-test',.25)]:
        obj=json.load(tar.extractfile('tutorial-dev/'+stage+'.json'))
        rows=obj['records'] if isinstance(obj,dict) else obj
        assert len(rows)==100
        val=sum(r['pred']==r['gold'] for r in rows)/len(rows)
        assert isclose(val,acc)
        print(stage,val)
    assert '42.00%' in tar.extractfile('tutorial.log').read().decode()
with tempfile.TemporaryDirectory(dir=out) as d:
    d=Path(d);path=d/'rows.jsonl'
    labels=['negative','neutral','positive']
    gold=[0,0,1,2]; pred=[1,0,1,2]
    path.write_text(''.join(json.dumps(dict(text=str(i),label=labels[g],pred=labels[p],logits=([-0.1,0,-1] if i==0 else [int(j==p) for j in range(3)])))+'\n' for i,(g,p) in enumerate(zip(gold,pred))))
    score=json.loads(subprocess.check_output([sys.executable,'-B',str(root/'src/score.py'),str(path)]))
    assert isclose(score['macro_f1'],7/9) and score['accuracy']==.75
    for mode in ['instruction','calibrate']:
        dest=d/mode
        subprocess.run([sys.executable,'-B',str(root/'src/analyze.py'),mode,str(path),str(dest)],check=True)
        decision=json.loads((dest/'decision.json').read_text())
        assert decision['target']=='negative' and decision['motivating_examples'][0]['text']=='0'
        if mode=='calibrate': assert decision['bias']==.25 and decision['dev_macro_f1']['0.25']==1
    print('handcomputed macro-F1 7/9, accuracy 3/4, two-round target selection, and tie to smallest offset passed')
