import json, hashlib, itertools, sys
from pathlib import Path
from collections import Counter,defaultdict
from statistics import mean,stdev
from zipfile import ZipFile
sys.path.insert(0,".")
from exercises import coverage_transitions,group_signal
def read(f):
    return json.loads(Path(f).read_bytes())
a=read('analysis.json')
m=read('run/manifest.json')
with ZipFile('../eval/part3-analysis.zip') as z:
    for file in z.namelist():
        if file not in ('exercises.py','run/train/train.log'):
            assert z.read(file)==Path(file).read_bytes()
assert group_signal({(1,i):r for i,r in enumerate(itertools.product([0,1],repeat=4))})=={1:dict(all_wrong=1,all_correct=1,mixed=14)}
for i,j in itertools.product(range(9), repeat=2):
    assert coverage_transitions({'x':i},{'x':j})[['neither','gained','lost','retained'][2*bool(i)+bool(j)]]==1
ids=[]
for s in range(1,129):
    rs=list(map(json.loads,open(f'run/train/rollouts/{s}.jsonl')))
    assert len(rs)==4 and all(r['step']==s and r['score'] in (0,1) for r in rs)
    q,={m['train_prompt_ids'][hashlib.sha256(r['input'].encode()).hexdigest()] for r in rs}
    ids.append(q)
    c=sum(r['score'] for r in rs)
    assert a['groups_by_step'][str(s)]==dict(all_correct=int(c==4),all_wrong=int(c==0),mixed=int(0<c<4))
assert sorted(ids)==sorted(m['train_ids']) and len(set(ids))==128
for k,v in a['groups_total'].items():
    assert sum(b[k] for b in a['groups_by_step'].values())==v and a['group_fractions'][k]==v/128
print(a['groups_total'])
allrows=[]
for directory in ('run/original','run/grpo','../eval'):
    rows=list(map(json.loads,open(directory+'/rollouts.jsonl')))
    assert Counter(r['benchmark'] for r in rows)==dict(math500=4000,aime24=240,aime25=240,aime26=240)
    idx={(r['benchmark'],r['id'],r['draw']):(r['problem'],r['answer'],r['seed']) for r in rows}
    assert len(idx)==4720
    if allrows: assert idx==reference
    reference=idx
    meta=read(directory+'/generation.json')
    settings={k:v for k,v in meta.items() if k not in ('arm','seconds_by_draw')}
    if allrows: assert settings==first
    first=settings
    allrows.append((rows,meta['seconds_by_draw']))
for b,n in [('math500',500),('aime',90)]:
    d=a['benchmarks'][b]
    sets=[]
    for arm,(rows,times) in zip(['original','grpo','extra'],allrows):
        answers=defaultdict(dict)
        tokens=0
        for r in rows:
            if r['benchmark'].startswith(b):
                key=r['id'] if b=='math500' else r['benchmark']+'/'+r['id']
                answers[key][r['draw']]=r['correct']
                if arm!='grpo' or not r['draw']:tokens+=r['tokens']
        assert len(answers)==n and all(set(x)==set(range(8)) for x in answers.values())
        secs=sum(sum(t[:1] if arm=='grpo' else t) for k,t in times.items() if k.startswith(b))
        print(b,arm,tokens,secs)
        if arm=='extra': continue
        sets.append({q for q,x in answers.items() if any(x.values())})
        for k in (1,4,8):
            score=mean(any(c) for x in answers.values() for c in itertools.combinations(x.values(),k))
            assert abs(score-d[arm][f'pass@{k}'])<1e-10
        cost=d['inference_cost']['original_k8' if arm=='original' else 'grpo_k1']
        assert tokens==cost['tokens'] and abs(secs-cost['generation_seconds'])<1e-8
    x,y=sets
    assert d['observed_eight_draw_transitions']==dict(retained=len(x&y),lost=len(x-y),gained=len(y-x),neither=n-len(x|y),lost_ids=sorted(x-y),gained_ids=sorted(y-x))
    for k,z in d['original_five_inference_runs'].items():
        rates=[r[b][k] for r in read('run/original/replicates.json')['runs']]
        assert z['mean']==mean(rates) and z['sample_sd']==stdev(rates)
print('PASS')
