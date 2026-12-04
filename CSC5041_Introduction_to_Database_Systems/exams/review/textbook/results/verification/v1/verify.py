from pathlib import Path
from itertools import combinations
import json, hashlib, platform
BASE=Path(__file__).resolve().parents[3]
OUT=Path(__file__).resolve().parent
checks=[]
def ck(name,actual,expected):
    ok=actual==expected
    checks.append({'name':name,'actual':actual,'expected':expected,'pass':ok})
def fd(*pairs): return [(frozenset(x),frozenset(y)) for x,y in pairs]
def subsets(u):
    u=sorted(u)
    return [frozenset(x) for n in range(len(u)+1) for x in combinations(u,n)]
def clo(x,f):
    x=set(x)
    while True:
        y=x.copy()
        for a,b in f:
            if a<=x:x|=b
        if x==y:return frozenset(x)
def keys(u,f):
    found=[]
    for x in subsets(u):
        if not any(k<=x for k in found) and set(u)<=clo(x,f):found.append(x)
    return found
def ks(u,f):return sorted(''.join(sorted(x)) for x in keys(u,f))
def proj(u,f):
    u=frozenset(u)
    return [(x,frozenset([a])) for x in subsets(u) for a in sorted((clo(x,f)&u)-x)]
def nf(u,f):
    u=frozenset(u);k=keys(u,f);prime=frozenset().union(*k);p=proj(u,f)
    bad=[(x,y) for x,y in p if not u<=clo(x,f)]
    if not bad:return 'BCNF'
    if all(y<=prime for x,y in bad):return '3NF'
    if all(not ((clo(x,f)&u)-key-prime) for key in k for x in subsets(key) if x<key):return '2NF'
    return '1NF'
def minimal(f):
    return all(len(y)==1 and all(not y<=clo(x-{a},f) for a in x) and not y<=clo(x,f[:i]+f[i+1:]) for i,(x,y) in enumerate(f))
def preserve(parts,f):
    p=sum((proj(r,f) for r in parts),[])
    return all(y<=clo(x,p) for x,y in f)
def chase(u,parts,f):
    u=sorted(u); ix={a:i for i,a in enumerate(u)}
    rows=[['a'+a if a in p else f'b{i}_{a}' for a in u] for i,p in enumerate(parts)]
    history=[json.loads(json.dumps(rows))]
    while True:
        changed=False
        for x,y in f:
            for i,j in combinations(range(len(rows)),2):
                if all(rows[i][ix[a]]==rows[j][ix[a]] for a in x):
                    for a in y:
                        v,w=rows[i][ix[a]],rows[j][ix[a]]
                        if v!=w:
                            good,bad=(v,w) if v.startswith('a') else (w,v)
                            rows=[[good if z==bad else z for z in row] for row in rows]
                            changed=True
        if changed:history.append(json.loads(json.dumps(rows)))
        else:break
    return any(all(z=='a'+a for z,a in zip(row,u)) for row in rows),history
school=fd(('S','ND'),('D','O'),('C','T'),('SC','G'))
ck('school-key',ks('SND OCTG'.replace(' ',''),school),['CS'])
for r,expected in [('SND OCTG'.replace(' ',''),'1NF'),('SNDO','2NF'),('SND','BCNF'),('DO','BCNF'),('CT','BCNF'),('SCG','BCNF')]: ck('school-nf-'+r,nf(r,school),expected)
f=fd(('A','B'),('BC','A'),('D','E'))
ck('two-keys',ks('ABCDE',f),['ACD','BCD'])
t=fd(('A','B'),('B','D'),('A','D'),('AC','E'),('E','C'))
tm=fd(('A','B'),('B','D'),('AC','E'),('E','C'))
ck('tutorial-keys',ks('ABCDE',t),['AC','AE'])
for x,expected in [('A','ABD'),('E','CE'),('AC','ABCDE'),('AE','ABCDE'),('BC','BCD')]:ck('tutorial-closure-'+x,''.join(sorted(clo(x,t))),expected)
ck('tutorial-minimal',minimal(tm),True)
ck('tutorial-equivalent-all-subsets',all(clo(x,t)==clo(x,tm) for x in subsets('ABCDE')),True)
for parts,nfs,pre in [(['AB','BD','ACE'],['BCNF','BCNF','3NF'],True),(['BD','AB','EC','AE'],['BCNF']*4,False)]:
    name='tutorial-decomp-'+'-'.join(parts)
    ck(name+'-nfs',[nf(r,t) for r in parts],nfs)
    ck(name+'-preserve',preserve(parts,t),pre)
    ck(name+'-lossless',chase('ABCDE',parts,t)[0],True)
f=fd(('A','BCD'),('B','CDE'),('AC','E'))
m=fd(('A','B'),('B','C'),('B','D'),('B','E'))
ck('slides-cover-minimal',minimal(m),True)
ck('slides-cover-equivalent',all(clo(x,f)==clo(x,m) for x in subsets('ABCDEG')),True)
ck('slides-key',ks('ABCDEG',f),['AG'])
ck('slides-decomp-nfs',[nf(r,f) for r in ['AB','BCDE','AG']],['BCNF']*3)
ck('slides-decomp-lossless',chase('ABCDEG',['AB','BCDE','AG'],f)[0],True)
h=fd(('PS','Q'),('QS','U'),('QT','W'),('PT','SW'),('PW','T'),('PTW','O'))
hm=fd(('PS','Q'),('QS','U'),('QT','W'),('PT','S'),('PW','T'),('PT','O'))
ck('HW2-PQ-closure',''.join(sorted(clo('PQ',h))),'PQ')
ck('HW2-keys',ks('PQOSTUVWX',h),['PTVX','PVWX'])
ck('HW2-nf',nf('PQOSTUVWX',h),'1NF')
ck('HW2-cover-minimal',minimal(hm),True)
ck('HW2-cover-equivalent-all-512-subsets',all(clo(x,h)==clo(x,hm) for x in subsets('PQOSTUVWX')),True)
parts=['PSTO','PSQ','QSU','QTW','PWT','PTVX']
ck('HW2-synthesis-nfs',[nf(r,h) for r in parts],['BCNF']*6)
ck('HW2-synthesis-preserve',preserve(parts,h),True)
ck('HW2-synthesis-lossless',chase('PQOSTUVWX',parts,h)[0],True)
sh=fd(('S','C'),('SD','G'),('GC','V'))
for parts,pre in [(['SC','SGV','SDG'],False),(['GCV','SC','SDG'],True)]:
    label='shipping-'+'-'.join(parts)
    ck(label+'-nf',[nf(r,sh) for r in parts],['BCNF']*3)
    ck(label+'-preserve',preserve(parts,sh),pre)
    ck(label+'-lossless',chase('SCDGV',parts,sh)[0],True)
ch=fd(('A','B'),('B','C'),('C','D'))
ck('chase-example',chase('ABCD',['AB','BC','CD'],ch)[0],True)
# Every displayed tree is represented as (separators, children); leaves are lists.
def validate(tree,root=True):
    if isinstance(tree,list):
        assert tree==sorted(tree) and len(set(tree))==len(tree)
        assert (1 if root else 2)<=len(tree)<=4
        return tree,0
    seps,children=tree
    assert len(children)==len(seps)+1
    assert (1 if root else 2)<=len(seps)<=4 and seps==sorted(seps)
    vals=[validate(c,False) for c in children]
    assert len(set(h for _,h in vals))==1
    for i,k in enumerate(seps):assert max(vals[i][0])<k<=min(vals[i+1][0])
    return sum((v for v,h in vals),[]),vals[0][1]+1
initial=([13,17,24,30],[[2,3,5,7],[14,16],[19,20,22],[24,27,29],[33,34,38,39]])
insert=([17],[([5,13],[[2,3],[5,7,8],[14,16]]),([24,30],[[19,20,22],[24,27,29],[33,34,38,39]])])
borrow=([17],[([5,13],[[2,3],[5,7,8],[14,16]]),([27,30],[[22,24],[27,29],[33,34,38,39]])])
merge=([5,13,17,30],[[2,3],[5,7,8],[14,16],[22,27,29],[33,34,38,39]])
a,height=validate(initial)
for name,tree,expected in [('insert8',insert,sorted(a+[8])),('delete19-delete20-borrow',borrow,sorted(set(a+[8])-{19,20})),('delete24-merge-root',merge,sorted(set(a+[8])-{19,20,24}))]:
    v,h=validate(tree);ck('bplus-'+name,v,expected)
# Buffers use independent per-page access and arrival counters, not the author's queue implementation.
def cache(seq,policy):
    pages={};trace=[];faults=0
    for t,p in enumerate(seq,1):
        hit=p in pages;victim=None
        if hit:pages[p]['access']=t
        else:
            faults+=1
            if len(pages)==3:
                if policy=='LRU':victim=min(pages,key=lambda p:pages[p]['access'])
                elif policy=='MRU':victim=max(pages,key=lambda p:pages[p]['access'])
                else:victim=min(pages,key=lambda p:pages[p]['arrival'])
                del pages[victim]
            pages[p]={'arrival':t,'access':t}
        trace.append({'step':t,'page':p,'hit':hit,'victim':victim,'resident':sorted(pages)})
    return faults,trace
seq=[1,2,3,4,3,4,1,2,4,5,2,1,3,2,1,4]
caches={k:cache(seq,k) for k in ['LRU','MRU','FIFO']}
for policy,end in [('LRU',[1,2,4]),('MRU',[1,3,4]),('FIFO',[2,3,4])]:ck('short-cache-'+policy,cache([1,2,3,1,2,4],policy)[1][-1]['resident'],end)
ops=[(1,'r','x'),(3,'r','z'),(2,'r','y'),(1,'r','y'),(2,'r','z'),(3,'r','x'),(3,'w','z'),(1,'w','x'),(2,'w','y'),(3,'w','x'),(1,'w','y'),(2,'w','z')]
edges=set()
for i,(a,o,x) in enumerate(ops):
    for b,p,y in ops[i+1:]:
        if a!=b and x==y and 'w' in (o,p):edges.add((a,b))
ck('HW2-conflicts',sorted(edges),[(1,2),(1,3),(2,1),(2,3),(3,1),(3,2)])
locks={};waits=set();blocked=set()
for t,op,x in ops[:9]:
    if t in blocked:continue
    holders=locks.setdefault(x,{})
    conflicts=[h for h,v in holders.items() if h!=t and (op=='w' or v=='w')]
    if conflicts:
        waits|={(t,h) for h in conflicts};blocked.add(t)
    else:holders[t]=op
ck('HW2-wait-for-t9',sorted(waits),[(1,3),(2,1),(3,2)])
# Dynamic hash exact partitions.
ck('extendible-000',[v for v in [4,12,32,16,20] if v%8==0],[32,16])
ck('extendible-100',[v for v in [4,12,32,16,20] if v%8==4],[4,12,20])
ck('linear-split0',{str(k):[v for v in [32,44,36] if v%8==k] for k in [0,4]},{'0':[32],'4':[44,36]})
ck('page-capacity',(4096-96)//104,38)
inputs={str(p.relative_to(BASE)):hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted((BASE/'chapters').glob('*.tex')) if p.stem in ['09','10','11','12','13','14']}
output={'executor':'/root/technical_verify','python':platform.python_version(),'input_hashes':inputs,'checks':checks,'pass_count':sum(x['pass'] for x in checks),'fail_count':sum(not x['pass'] for x in checks),'cache':caches,'chase_demo':chase('ABCD',['AB','BC','CD'],ch)[1]}
(OUT/'result.json').write_text(json.dumps(output,ensure_ascii=False,indent=2))
print(json.dumps({'pass_count':output['pass_count'],'failures':[x for x in checks if not x['pass']],'cache_faults':{k:v[0] for k,v in caches.items()}},ensure_ascii=False,indent=2))
