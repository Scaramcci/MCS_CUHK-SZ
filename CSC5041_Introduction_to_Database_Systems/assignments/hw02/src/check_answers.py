"""Author self-checks for the AI-generated reference solution; standard library only."""
import hashlib
import itertools
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ATTRS = frozenset('PQOSTUVWX')
F = [(set(a), set(b)) for a, b in [('PS','Q'),('QS','U'),('QT','W'),('PT','SW'),('PW','T'),('PTW','O')]]
FM = [(set(a), set(b)) for a, b in [('PS','Q'),('QS','U'),('QT','W'),('PT','S'),('PW','T'),('PT','O')]]

def closure(seed, deps):
    out = set(seed)
    while True:
        old = out.copy()
        for left, right in deps:
            if left <= out:
                out |= right
        if old == out:
            return out

def subsets(items):
    items = sorted(items)
    for n in range(len(items)+1):
        for seq in itertools.combinations(items,n):
            yield set(seq)

def project(schema):
    schema = set(schema)
    return [(s, (closure(s,F)&schema)-s) for s in subsets(schema) if (closure(s,F)&schema)-s]

def chase(schemas):
    cols = sorted(ATTRS)
    rows = [[f'a_{c}' if c in s else f'b_{i}_{c}' for c in cols] for i,s in enumerate(schemas)]
    while True:
        changed = False
        for left,right in F:
            for r,s in itertools.combinations(rows,2):
                if all(r[cols.index(c)] == s[cols.index(c)] for c in left):
                    for c in right:
                        j=cols.index(c); x,y=r[j],s[j]
                        if x==y: continue
                        keep,drop=sorted([x,y])
                        for row in rows:
                            row[:]=[keep if v==drop else v for v in row]
                        changed=True
        if not changed: break
    return any(all(v==f'a_{c}' for c,v in zip(cols,row)) for row in rows), rows

def run():
    keys=[]
    for s in subsets(ATTRS):
        if closure(s,F)==ATTRS and not any(k <= s for k in keys): keys.append(s)
    assert {''.join(sorted(k)) for k in keys} == {'PTVX','PVWX'}
    assert closure('PQ',F)==set('PQ')
    assert all(closure(s,F)==closure(s,FM) for s in subsets(ATTRS))
    for i,(left,right) in enumerate(FM):
        assert not right <= closure(left,FM[:i]+FM[i+1:])
        assert all(not right <= closure(left-{a},FM) for a in left)
    d3=['PSQ','QSU','QTW','PTSO','PWT','PTVX']
    db=['QSU','PSQ','PTSO','PTW','PTVX']
    given=['PQSXO','QSUW','QTOV']
    checks={}
    for name,schemas in [('3NF',d3),('BCNF',db),('given',given)]:
        deps=sum((project(s) for s in schemas),[])
        preserved=[a <= closure(l,deps) for l,a in F]
        lossless, tableau=chase(schemas)
        checks[name]={'schemas':schemas,'lossless':lossless,'preserves_original_dependencies':preserved,'chase':tableau}
        for schema in schemas if name!='given' else []:
            ss=set(schema)
            ks=[s for s in subsets(ss) if ss <= closure(s,F) and not any(ss <= closure(s-{a},F) for a in s)]
            prime=set().union(*ks)
            for left,right in project(schema):
                assert ss <= closure(left,F) or (name=='3NF' and right <= prime)
    assert checks['3NF']['lossless'] and all(checks['3NF']['preserves_original_dependencies'])
    assert checks['BCNF']['lossless'] and checks['BCNF']['preserves_original_dependencies']==[True,True,False,True,True,True]
    assert not checks['given']['lossless']
    refs=[1,2,3,4,3,4,1,2,4,5,2,1,3,2,1,4]
    pages={}
    for policy in ['LRU','MRU','FIFO']:
        frames=[None]*3; order=[]; rows=[]
        for n,p in enumerate(refs,1):
            hit=p in frames; ev=None
            if not hit:
                if None in frames: index=frames.index(None)
                else:
                    ev=order.pop(-1 if policy=='MRU' else 0); index=frames.index(ev)
                frames[index]=p; order.append(p)
            elif policy!='FIFO': order.remove(p); order.append(p)
            rows.append({'step':n,'request':p,'frames':frames.copy(),'evicted':ev,'hit':hit})
        pages[policy]={'faults':sum(not r['hit'] for r in rows),'rows':rows}
        assert pages[policy]['faults']==10
    schedule=[(1,'R','x'),(3,'R','z'),(2,'R','y'),(1,'R','y'),(2,'R','z'),(3,'R','x'),(3,'W','z'),(1,'W','x'),(2,'W','y'),(3,'W','x'),(1,'W','y'),(2,'W','z')]
    edges=set()
    for i,(t,op,a) in enumerate(schedule):
        for u,op2,b in schedule[i+1:]:
            if t!=u and a==b and 'W' in (op,op2): edges.add((t,u))
    assert edges==set(itertools.permutations([1,2,3],2))
    record={'kind':'author self-check; not independent verification','keys':[sorted(k) for k in keys], 'decompositions':checks,'pages':pages,'precedence_edges':sorted(edges),'input_sha256':hashlib.sha256((ROOT/'requirements/Assignment_2_Questions.pdf').read_bytes()).hexdigest(),'script_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}
    print(json.dumps(record,indent=2))

if __name__=='__main__': run()
