import itertools,json,hashlib
from pathlib import Path
O=Path('/tmp/c5041-final')
def sets(u):
 return [frozenset(x) for n in range(len(u)+1) for x in itertools.combinations(sorted(u),n)]
def closure(x,f):
 x=set(x)
 while True:
  old=x.copy()
  for a,b in f:
   if set(a)<=x:x.update(b)
  if x==old:return x
def projection(u,f):
 return [(''.join(sorted(x)),a) for x in sets(u) for a in sorted((closure(x,f)&set(u))-x)]
def keys(u,f):
 out=[]
 for x in sets(u):
  if not any(k<=x for k in out) and set(u)<=closure(x,f):out.append(x)
 return [''.join(sorted(k)) for k in out]
def bcnf(u,f):return all(set(u)<=closure(x,f) for x,y in projection(u,f))
f=[('PV','TU'),('PL','SV'),('QSV','P'),('ST','W'),('U','QL'),('T','S')]
g=[('PV','T'),('PV','U'),('PL','V'),('QSV','P'),('T','W'),('U','Q'),('U','L'),('T','S')]
assert all(closure(x,f)==closure(x,g) for x in sets('PQLSTUVW'))
assert all(not set(y)<=closure(x,g[:i]+g[i+1:]) for i,(x,y) in enumerate(g))
assert all(not set(y)<=closure(set(x)-{a},g) for x,y in g for a in x)
parts=['UQL','STW','PTUV']
assert all(bcnf(p,f) for p in parts)
# Chase for supplied decomposition.
u=sorted('PQLSTUVW');rows=[['a'+a if a in p else f'b{i}_{a}' for a in u] for i,p in enumerate(['UQL','STW','PSTVU'])];traces=[json.loads(json.dumps(rows))]
while True:
 old=json.loads(json.dumps(rows))
 for x,y in f:
  for i,j in itertools.combinations(range(3),2):
   if all(rows[i][u.index(a)]==rows[j][u.index(a)] for a in x):
    for a in y:
     v,w=rows[i][u.index(a)],rows[j][u.index(a)]
     if v!=w:
      good,bad=(v,w) if v.startswith('a') else (w,v)
      rows=[[good if z==bad else z for z in r] for r in rows]
 if rows==old:break
 traces.append(json.loads(json.dumps(rows)))
assert any(all(z=='a'+a for a,z in zip(u,row)) for row in rows)
def cache(seq,cap,policy):
 pages={};out=[]
 for t,p in enumerate(seq,1):
  hit=p in pages;victim=None
  if hit:pages[p][1]=t
  else:
   if len(pages)==cap:
    victim=(max if policy=='MRU' else min)(pages,key=lambda k:pages[k][0 if policy=='FIFO' else 1]);del pages[victim]
   pages[p]=[t,t]
  out.append({'step':t,'page':p,'resident':sorted(pages),'hit':hit,'evicted':victim})
 return {'hits':sum(t['hit'] for t in out),'misses':sum(not t['hit'] for t in out),'hit_steps':[t['step'] for t in out if t['hit']],'trace':out}
seqs={'2025-2026':(3,[2,5,8,6,8,3,9,4,6,2,5,8,1,3]),'2024-2025':(4,[2,5,8,3,9,4,6,2,5,8,1,3,9,6,7]),'2023-2024':(4,[3,6,1,7,5,2,4,3,7,1,6,5,2,4,7])}
caches={year:{p:cache(seq,cap,p) for p in ['LRU','MRU','FIFO']} for year,(cap,seq) in seqs.items()}
ops=[(3,'R','X'),(1,'W','Y'),(2,'R','X'),(3,'W','Y'),(4,'R','Z'),(2,'W','Z'),(3,'W','X'),(2,'R','Y'),(1,'W','V')]
edges={}
for i,(a,o,x) in enumerate(ops):
 for j in range(i+1,len(ops)):
  b,p,y=ops[j]
  if a!=b and x==y and 'W' in (o,p):edges.setdefault(f'{a}->{b}',[]).append([i+1,j+1])
# Exhaust all C(8,4)=70 merges preserving each transaction's read/write order.
a=[(1,'R','A'),(1,'W','A'),(1,'R','B'),(1,'W','B')];b=[(2,'R','B'),(2,'W','B'),(2,'R','A'),(2,'W','A')]
serializable=[]
for positions in itertools.combinations(range(8),4):
 ai=iter(a);bi=iter(b);s=[next(ai) if i in positions else next(bi) for i in range(8)];e=set()
 for i,(t,o,x) in enumerate(s):
  for v,p,y in s[i+1:]:
   if t!=v and x==y and 'W' in (o,p):e.add((t,v))
 if len(e)<2:serializable.append(s)
assert len(serializable)==2
r={'q3_minimal':g,'q3_keys':keys('PQLSTUVW',f),'q3_lossless_chase_columns':u,'q3_lossless_chase':traces,'q3_bcnf':{p:keys(p,f) for p in parts},'q4':caches,'q5a_edges':edges,'q5b_all_merges':70,'q5b_serializable_count':len(serializable),'q5b_serializable':serializable,'input_hashes':{p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in O.glob('202*-202*.txt')}}
(O/'independent-verification.json').write_text(json.dumps(r,ensure_ascii=False,indent=2))
print('Q3 keys:',r['q3_keys'],'BCNF keys:',r['q3_bcnf'])
print('Q4:',{y:{p:{k:z[k] for k in ['hits','misses','hit_steps']} for p,z in v.items()} for y,v in caches.items()})
print('Q5a:',edges,'Q5b serializable merges:',len(serializable))
