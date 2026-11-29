"""Author re-run of existing arithmetic checks; not independent review of this rewrite."""
from collections import Counter,deque
from fractions import Fraction as F
from itertools import product
from functools import lru_cache
import heapq,json
from pathlib import Path
checks={}
def check(k,actual,expected):
 assert actual==expected,(k,actual,expected)
 checks[k]={'actual':str(actual),'expected':str(expected),'pass':True}
s=(2,8,3,1,6,4,7,0,5);seen={s};q=deque([(s,0)]);levels=Counter()
while q:
 s,d=q.popleft();levels[d]+=1
 if d==5:continue
 z=s.index(0);r,c=divmod(z,3)
 for dr,dc in ((0,1),(0,-1),(1,0),(-1,0)):
  rr,cc=r+dr,c+dc
  if 0<=rr<3 and 0<=cc<3:
   a=list(s);v=rr*3+cc;a[z],a[v]=a[v],a[z];t=tuple(a)
   if t not in seen:seen.add(t);q.append((t,d+1))
check('BFS levels',[levels[i] for i in range(6)],[1,3,5,10,14,28])
check('BFS checked',sum(levels[i] for i in range(5))+levels[5]//2,47)
def undirected(edges):
 g={}
 for a,b,w in edges:g.setdefault(a,[]).append((b,w));g.setdefault(b,[]).append((a,w))
 return g
g=undirected([('a','b',4),('a','h',8),('b','h',1),('b','c',8),('h','i',7),('h','g',1),('i','c',2),('i','g',6),('c','d',7),('c','f',4),('g','f',2),('f','d',14),('f','e',10),('d','e',9)])
def search(g,start,goal=None,h=None):
 dist={start:0};queue=[(0,start)];settled=set();order=[];parent={}
 while queue:
  _,u=heapq.heappop(queue)
  if u in settled:continue
  settled.add(u);order.append(u)
  if u==goal:break
  for v,w in g[u]:
   d=dist[u]+w
   if d<dist.get(v,10**9):dist[v]=d;parent[v]=u;heapq.heappush(queue,(d+(h or {}).get(v,0),v))
 return order,dist,parent
order,d,p=search(g,'a')
check('Dijkstra order',','.join(order),'a,b,h,g,f,c,i,e,d')
check('Dijkstra distances',d,dict(a=0,b=4,h=5,c=12,i=12,g=6,f=8,d=19,e=18))
g=undirected([('A','X',17),('X','B',16),('X','C',11),('C','L',20),('C','W',11),('B','W',12),('B','S',7),('B','T',17),('S','H',6),('W','K',10),('W','T',9)])
h=dict(A=30,X=27,B=16,C=17,L=33,W=9,K=19,T=0,S=17,H=22)
for b,expected in [(16,'A,X,C,W,T'),(6,'A,X,B,C,W,T')]:
 h['B']=b;order,d,p=search(g,'A','T',h)
 check('Astar '+str(b)+' order',','.join(order),expected);check('Astar '+str(b)+' cost',d['T'],48)
def dfs(g,roots):
 seen=set();clock=0;tim={};order=[]
 def visit(u):
  nonlocal clock
  seen.add(u);clock+=1;tim[u]=[clock];order.append(u)
  for v in g[u]:
   if v not in seen:visit(v)
  clock+=1;tim[u].append(clock)
 for u in roots:
  if u not in seen:visit(u)
 return order,tim
g=dict(q=['s','t','w'],r=['u','y'],s=['v'],t=['x','y'],u=['y'],v=['w'],w=['s'],x=['z'],y=['q'],z=['x'])
order,tim=dfs(g,['v']+sorted(g))
check('DFS4 order',','.join(order),'v,w,s,q,t,x,z,y,r,u')
check('DFS4 times',tim,{'v':[1,6],'w':[2,5],'s':[3,4],'q':[7,16],'t':[8,15],'x':[9,12],'z':[10,11],'y':[13,14],'r':[17,20],'u':[18,19]})
topo='p,n,o,s,m,r,y,v,x,w,z,u,q,t'.split(',');pos={v:i for i,v in enumerate(topo)}
adj=dict(p=['o','s','z'],n=['o','q','u'],o=['r','s','v'],s=['r'],m=['q','r','x'],r=['u','y'],y=['v'],v=['w','x'],w=['z'],u=['t'],q=['t'])
check('Topological every edge',all(pos[u]<pos[v] for u,vs in adj.items() for v in vs),True)
check('Chess branching',5+4+4+3+13+10+5,44);check('3 ply',44**3,85184);check('all nonroot',44+44**2+44**3,87164)
lines=[(0,1,2),(3,4,5),(6,7,8),(0,3,6),(1,4,7),(2,5,8),(0,4,8),(2,4,6)]
def win(s):
 for a,b,c in lines:
  if s[a]!='.' and s[a]==s[b]==s[c]:return s[a]
 return None
for seq in [[2,5,3,1,9,6,4,7,8],[2,3,5,8,1,9,6,4,7]]:
 s=['.']*9
 for i,v in enumerate(seq):
  assert s[v-1]=='.';assert not win(s);s[v-1]='X' if i%2==0 else 'O'
 check('Continuation '+str(seq),win(s),None)
def score(s):return sum(all(s[i]!='O' for i in l) for l in lines)-sum(all(s[i]!='X' for i in l) for l in lines)
s=['.']*9;s[4]='X';s[1]='O'
check('Initial open lines',score(s),2)
mins=[]
for x in [0,3,6,7]:
 t=s.copy();t[x]='X';vals=[]
 for o in range(9):
  if t[o]=='.':u=t.copy();u[o]='O';vals.append(score(u))
 mins.append(min(vals))
check('Game4 min scores',mins,[1,0,1,0])
terminal=Counter()
def walk(s,turn,depth):
 w=win(s)
 if w or '.' not in s:terminal[depth,w or 'draw']+=1;return
 for i,c in enumerate(s):
  if c=='.':walk(s[:i]+turn+s[i+1:],'O' if turn=='X' else 'X',depth+1)
walk('.'*9,'X',0)
check('Game5 depth5',terminal[5,'X'],1440);check('Game5 depth6',terminal[6,'O'],5328)
check('Game5 depth9 X',terminal[9,'X'],81792);check('Game5 depth9 draw',terminal[9,'draw'],46080)
assign=dict(zip('abcde',[1,2,3,2,1]));edges=['ab','ac','ad','bc','be','cd','ce','de']
check('CSP1 constraints',all(assign[a]!=assign[b] for a,b in edges) and assign['a'] in [1,2] and assign['b'] in [1,2,3],True)
a,b,c=True,False,True
check('LogicA counterexample',((a or b) and ((not a) or c)) and not(not(b or c)),True)
satisfying=[]
for p,q,r,s in product([False,True],repeat=4):
 clauses=[p or q or not r or s,not p or r or s,not q or not r,p or not s,not p or not r,r]
 if all(clauses):satisfying.append((p,q,r,s))
check('LogicB satisfiable assignments',satisfying,[])
p,q,r=True,True,False
check('LogicC count',sum([p or not q,not p or q,q or r,q or not r,not q or not r]),5)
sat=[]
for a,b,c in product([False,True],repeat=3):
 if ((not a) or b) and ((not b) or c) and ((not c) or not a):sat.append((a,b,c))
check('LogicD assignments',sat,[(False,False,False),(False,False,True),(False,True,True)])
check('Bayes preparation',(F(1,4)*F(1,4))/(F(1,4)*F(1,4)+F(9,10)*F(3,4)),F(5,59))
sm=F(7,20)*F(6,7)*F(1,7)*F(2,7)*F(5,7);sn=F(13,20)*F(1,13)*F(3,13)*F(3,13)*F(9,13)
check('NB raw M',sm,F(3,343));check('NB raw N',sn,F(81,43940));check('NB posterior',sm/(sm+sn),F(43940,53201))
sm=F(8,22)*F(7,9)*F(2,9)*F(3,10)*F(6,9);sn=F(14,22)*F(2,15)*F(4,15)*F(4,16)*F(10,15)
check('NB smoothed posterior',sm/(sm+sn),F(10,13))
seq='SSRCCR RSSSRCCRSSC'.replace(' ','');count=Counter(zip(seq,seq[1:]));order='SCR'
check('Transitions',[[count[a,b] for b in order] for a in order],[[4,1,2],[0,2,2],[2,2,1]])
a=[[F(80,100),F(15,100),F(5,100)],[F(38,100),F(60,100),F(2,100)],[F(75,100),F(5,100),F(20,100)]]
pi=[F(638,929),F(245,929),F(46,929)]
check('Stationarity',[sum(pi[i]*a[i][j] for i in range(3)) for j in range(3)],pi)
check('3 sunny',pi[0]*F(16,25),F(10208,23225))
Path(__file__).with_name('independent-results.json').write_text(json.dumps({'executor':'root author self-check using existing checker','checks':checks,'total':len(checks)},ensure_ascii=False,indent=2)+'\n')
print(len(checks),'existing arithmetic checks passed (author re-run)')
