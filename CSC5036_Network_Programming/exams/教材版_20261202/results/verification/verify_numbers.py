#!/usr/bin/env python3
"""Independent recomputation of teaching examples; no experiments or source edits.
Run from any directory. The report binds results to current chapter hashes.
"""
from pathlib import Path
from fractions import Fraction as F
import hashlib, ipaddress, itertools, json, math, platform, re, sys
BASE=Path(__file__).resolve().parents[2]
checks=[]
def eq(name,actual,expected):
    if isinstance(actual,float) and isinstance(expected,(float,int)):
        ok=math.isclose(actual,expected,rel_tol=1e-10,abs_tol=1e-10)
    else:ok=actual==expected
    checks.append(dict(name=name,passed=ok,actual=actual,expected=expected))
    if not ok:print('FAIL',name,actual,expected)
# 01 and 02 units, schedules, link queues and packet recurrence.
eq('01 2MB upload seconds',2e6*8/8e6,2.)
eq('01 2MiB upload seconds',2*2**20*8/8e6,2.097152)
eq('01 wait for both',10+max(40,70)+5,85)
eq('01 wait for either',10+min(40,70)+5,55)
eq('02 full mesh n=4',4*3//2,6)
eq('02 queue fill seconds',2/(7-5),1.)
eq('02 single packet transmission ms',1000*8/8e6*1000,1.)
def pipeline(serial,prop,k):
    completed=[[0.]*k for _ in serial]
    times=[]
    for i,s in enumerate(serial):
        link_free=0
        row=[]
        for j in range(k):
            arrival=completed[i-1][j] if i else 0
            start=max(link_free,arrival)
            link_free=start+s
            completed[i][j]=link_free+prop[i]
            row.append((start,link_free,completed[i][j]))
        times.append(row)
    return times
r=pipeline([.8,.8],[2,2],3)
for j,e in enumerate([5.6,6.4,7.2]):eq(f'02 equal links arrival {j}',r[-1][j][-1],e)
r=pipeline([1,2],[1,1],4)
for j,e in enumerate([5,7,9,11]):eq(f'02 unequal links arrival {j}',r[-1][j][-1],e)
eq('02 last packet queue wait',r[1][3][0]-r[0][3][-1],3.)
# Check general equal-packet pipeline formula against recurrence, many link orders.
for serial in itertools.product([.5,1,2],repeat=3):
    t=pipeline(serial,[.4,.2,.6],5)[-1][-1][-1]
    eq(f'02 pipeline formula {serial}',t,sum(serial)+1.2+4*max(serial))
eq('02 BDP bytes',100e6*.05/8,625000.)
eq('02 window throughput Mbps',100000/.08/1e6,1.25)
eq('02 encapsulation',100+20+20,140)
# 03/04 TCP checksum, byte intervals, RTT filtering and seq-space.
sum16=0xffff+1;sum16=(sum16&0xffff)+(sum16>>16)
eq('03 checksum',(~sum16)&0xffff,0xfffe)
eq('03 receive window free',5000+3000-6200,1800)
s=F(7,8)*100+F(1,8)*140;v=F(3,4)*20+F(1,4)*abs(140-s)
eq('03 SRTT',float(s),105.)
eq('03 deviation',float(v),23.75)
eq('03 RTO',float(s+4*v),200.)
for seq,length,ack in [(1000,400,1400),(1400,200,1600),(1600,300,1900),(100,1,101),(101,300,401),(401,1,402),(901,1,902)]:eq(f'03 SEQ+length {seq}',seq+length,ack)
eq('04 stopwait bit/s',10000/(.01+.1),90909.0909090909)
eq('04 utilization percent',.01/.11*100,9.090909090909092)
eq('04 full-pipe window',math.ceil(1+1e6*.1/10000),11)
eq('04 GBN retransmission count',4+3,7)
eq('04 SR retransmission count',4+1,5)
eq('04 GBN 3bit max',2**3-1,7)
eq('04 SR 3bit max',2**3//2,4)
eq('04 GBN utilization',7/11*100,63.63636363636363)
eq('04 SR utilization',4/11*100,36.36363636363637)
eq('04 minimum GBN bits',next(k for k in range(1,10) if 2**k-1>=11),4)
eq('04 minimum SR bits',next(k for k in range(1,10) if 2**(k-1)>=11),5)
# Explicit old/new SR receive-window ambiguity.
eq('04 SR unsafe overlap K4 W3',set(range(3))&{3,0,1},{0,1})
eq('04 SR safe overlap K8 W4',set(range(4))&set(range(4,8)),set())
# 05 max-min constraints + controls.
for X,Y,result in [(1,1,[F(2,3),F(1,3),F(1,3),F(1,3)]),(12,9,[9,3,3,3])]:
    t=min(F(X,2),F(Y,3));rates=[X-t,t,t,t]
    eq(f'05 progressive filling {X},{Y}',rates,result)
    eq(f'05 X full {X},{Y}',rates[0]+rates[1],X)
    eq(f'05 Y full {X},{Y}',sum(rates[1:]),Y)
eq('05 AI MD',[(2+3)/2,(6+3)/2],[2.5,4.5])
eq('05 Reno threshold',12/2,6.)
eq('05 Reno temporary windows',[12/2+3+i for i in range(3)],[9.,10.,11.])
eq('05 new send bytes',min(18000,12*1000)-9000,3000)
eq('05 throughput Mbps',12000/.06*8/1e6,1.6)
# 06 framing and file batching.
eq('06 port hex',hex(8080),'0x1f90')
eq('06 partial-frame bytes',sum([2,7,7]),4+12)
eq('06 file batches',50*2**20//4096,12800)
# 07 use independent standard library subnet calculations.
for addr,net,bcast,mask,count in [('172.16.37.91/20','172.16.32.0','172.16.47.255','255.255.240.0',4096),('192.168.10.77/27','192.168.10.64','192.168.10.95','255.255.255.224',32)]:
    q=ipaddress.IPv4Interface(addr).network
    eq(f'07 {addr} network',str(q.network_address),net);eq(f'07 {addr} broadcast',str(q.broadcast_address),bcast)
    eq(f'07 {addr} mask',str(q.netmask),mask);eq(f'07 {addr} count',q.num_addresses,count)
eq('07 address bits',[format(x,'08b') for x in [172,16,37,91]],['10101100','00010000','00100101','01011011'])
remaining=4000-20;off=0;frags=[]
while remaining:
    size=min(remaining,(1500-20)//8*8)
    remaining-=size;frags.append([size+20,off//8,int(remaining>0)]);off+=size
eq('07 fragmentation total offset MF',frags,[[1500,0,1],[1500,185,1],[1040,370,0]])
routes=[(ipaddress.ip_network(net),hop) for net,hop in [('0.0.0.0/0','A'),('192.24.0.0/19','D'),('192.24.12.0/22','B')]]
for dest,hop in [('192.24.6.0','D'),('192.24.14.32','B'),('192.24.54.0','A')]:
    eq(f'07 LPM {dest}',max((x for x in routes if ipaddress.ip_address(dest) in x[0]),key=lambda x:x[0].prefixlen)[1],hop)
eq('07 aggregation',[str(x) for x in ipaddress.collapse_addresses([ipaddress.ip_network('192.168.8.0/24'),ipaddress.ip_network('192.168.9.0/24')])],['192.168.8.0/23'])
# 08 synchronous Bellman-Ford with complete snapshots and independent Dijkstra.
nodes=list('ABCDEFGH');edges='AB4 AE10 BG3 BF3 BE4 BC2 GF4 FE2 EC1 ED2 CD2 CH3'.split()
g={u:{} for u in nodes}
for x in edges:u,v,w=x[0],x[1],int(x[2:]);g[u][v]=w;g[v][u]=w
D={u:{v:0 if u==v else math.inf for v in nodes} for u in nodes};snap=[D];nexts=[]
for rnd in range(4):
    new={u:{} for u in nodes};nh={u:{} for u in nodes}
    for u in nodes:
        for v in nodes:
            if u==v:new[u][v]=0;nh[u][v]='--';continue
            choices=[(cost+D[x][v],x) for x,cost in g[u].items()]
            new[u][v],nh[u][v]=min(choices)
            if math.isinf(new[u][v]):nh[u][v]='--'
    D=new;snap.append(D);nexts.append(nh)
expected=[[0,math.inf,math.inf,math.inf,math.inf,math.inf,math.inf,math.inf],[0,4,math.inf,math.inf,10,math.inf,math.inf,math.inf],[0,4,6,12,8,7,7,math.inf],[0,4,6,8,7,7,7,9],[0,4,6,8,7,7,7,9]]
for r in range(5):eq(f'08 A complete DV round {r}',list(snap[r]['A'].values()),expected[r])
eq('08 A round2 next hops',list(nexts[1]['A'].values()),['--','B','B','E','B','B','B','--'])
eq('08 A final next hops',list(nexts[-1]['A'].values()),['--']+['B']*7)
eq('08 B round2 input vector',list(snap[2]['B'].values()),[4,0,2,4,3,3,3,5])
eq('08 E round2 input vector',list(snap[2]['E'].values()),[8,3,1,2,0,2,6,4])
d={u:0 if u=='A' else math.inf for u in nodes};prev={};visited=set();dj=[]
for u in 'ABCGFEDH':
    eq(f'08 Dijkstra extract {u}',d[u],min(d[v] for v in nodes if v not in visited))
    visited.add(u)
    for v,c in g[u].items():
        if v not in visited and d[u]+c<d[v]:d[v]=d[u]+c;prev[v]=u
    dj.append(d.copy())
for r,e in enumerate([expected[1], [0,4,6,math.inf,8,7,7,math.inf],expected[3]]+[expected[3]]*5):eq(f'08 Dijkstra snapshot {r}',list(dj[r].values()),e)
eq('08 shortest predecessors',prev,{'B':'A','E':'C','G':'B','F':'B','C':'B','D':'C','H':'C'})
# 09 exact successor and ring intervals.
def succ(k,ns):return next((x for x in sorted(ns) if x>=k),min(ns))
ns=[0,1,2,6]
for n,expectedf in [(0,[1,2,6]),(1,[2,6,6]),(2,[6,6,6]),(6,[0,0,2])]:eq(f'09 fingers node{n}',[succ((n+2**i)%8,ns) for i in range(3)],expectedf)
eq('09 key7 successor',succ(7,ns),0)
eq('09 node4 larger fingers',[succ((4+2**i)%16,[1,4,8,13]) for i in range(4)],[8,8,8,13])
eq('09 migrated keys after4',[k for k in range(8) if succ(k,ns)!=succ(k,ns+[4])],[3,4])
# 10 hashing, quorums and vector versions.
keys=[5,7,10,11,27,29,36,38,40];h=[x+1 for x in keys]
eq('10 modulo4',[x%4 for x in h],[2,0,3,0,0,2,1,3,1])
eq('10 modulo5',[x%5 for x in h],[1,3,1,2,3,0,2,4,1])
eq('10 moved count',sum(x%4!=x%5 for x in h),8)
for N,R,W,minimum in [(3,2,2,1),(5,3,3,1),(5,2,3,0)]:
    actual=min(len(set(a)&set(b)) for a in itertools.combinations(range(N),R) for b in itertools.combinations(range(N),W))
    eq(f'10 intersection N{N} R{R} W{W}',actual,minimum)
eq('10 vector merge',[max(a,b)+(i==0) for i,(a,b) in enumerate(zip([1,0],[0,1]))],[2,1])
# 11 HTTP costs, TTL, CDN and Zipf.
for mode,rtts,ms in [('nonpersistent',8,320),('persistent',5,200),('pipeline',3,120),('parallel',4,160)]:eq(f'11 HTTP {mode}',rtts*40,ms)
eq('11 fresh ttl',120-90,30);eq('11 expired',125>120,True)
eq('11 CDN hops',[4*3,2+4],[12,6]);eq('11 Zipf share',float(1/sum(F(1,k) for k in range(1,5))),.48)
# 12 RPC numerical state traces.
eq('12 duplicate debit',[100-10,100-10-10],[90,80]);eq('12 add stub',3+5,8)
# 13 GFS ideal I/O, chunk offsets and replication.
eq('13 single disk seconds',100e12/3e9,33333.333333333336)
eq('13 parallel scan seconds',100e12/(1000*3e9),33.333333333333336)
eq('13 daily expected failures',10000/1000,10.)
eq('13 block location',divmod(63*2**20,64*2**20),(0,63*2**20))
eq('13 split lengths MiB',[64-63,4-(64-63)],[1,3])
eq('13 disk write MiB',4*3,12);eq('13 normal disk read MiB',2,2)
eq('13 recovery MB/s',600000/(23.2*60),431.0344827586207)
# 14 clock arithmetic and event recurrences.
eq('14 ppm daily drift',86400*1e-6,.0864);eq('14 ppm days per second',1/(86400*1e-6),11.574074074074074)
T1,T2,T3,T4=100,160,170,140;delta=(T4-T1)-(T3-T2);offset=((T2-T1)+(T3-T4))/2
for name,a,e in [('network RTT',delta,30),('offset',offset,45),('received server time',T3+delta/2,185),('asymmetric true offset',T2-T1-8,52),('asymmetric error',(8-22)/2,-7)]:eq('14 '+name,a,e)
eq('14 account order',[1100*1.01,1000*1.01+100],[1111.,1110.])
vc=[[0]*3 for _ in range(3)];events={};lc=[0]*3;lam={}
for name,i,source in [('a',0,None),('b',0,None),('c',1,'b'),('d',1,None),('e',2,None),('f',2,'d')]:
    if source:vc[i]=[max(a,b) for a,b in zip(vc[i],events[source])];lc[i]=max(lc[i],lam[source])
    vc[i][i]+=1;lc[i]+=1;events[name]=vc[i][:];lam[name]=lc[i]
eq('14 vector clock all events',events,dict(a=[1,0,0],b=[2,0,0],c=[2,1,0],d=[2,2,0],e=[0,0,1],f=[2,2,2]))
eq('14 Lamport all events',lam,dict(a=1,b=2,c=3,d=4,e=1,f=5))
# 15 DAG and seven primitives, four exact integer vectors.
durations=[10,5,15,5,20,10];finish={}
for i,deps in [(0,[]),(1,[]),(2,[]),(3,[0]),(4,[1]),(5,[3,4])]:finish[i]=max([finish[j] for j in deps] or [0])+durations[i]
eq('15 total serial work',sum(durations),65);eq('15 critical path',max(finish.values()),35)
eq('15 speedup',65/35,1.8571428571428572);eq('15 efficiency',65/35/3*100,61.904761904761905)
eq('15 Amdahl',1/(.2+.8/4),2.5)
A=[[1,2,3,4],[5,6,7,8],[9,10,11,12],[13,14,15,16]]
add=lambda a,b:[x+y for x,y in zip(a,b)]
eq('15 reduce first root',add(A[0],A[1]),[6,8,10,12]);eq('15 reduce other subtree',add(A[2],A[3]),[22,24,26,28])
eq('15 reduced output',[sum(x) for x in zip(*A)],[28,32,36,40])
eq('15 scattered vector sum',add([1,2,3,4],[10,20,30,40]),[11,22,33,44])
# 16 compare per-round constructions with closed forms for all p=2^L cases.
for p in [2,4,8,16]:
    L=int(math.log2(p));n=1024*p;a,b,c=5.,.01,.002;q=(p-1)/p
    scatter=sum(a+n/(2**k)*b for k in range(1,L+1));bcast=sum(a+n*b for _ in range(L));reduce=sum(a+n*b+n*c for _ in range(L))
    ag=sum(a+n/p*b for _ in range(p-1));rs=sum(a+n/p*b+n/p*c for _ in range(p-1))
    formulas=[('scatter',scatter,L*a+q*n*b),('gather+bcast',scatter+bcast,2*L*a+(L+q)*n*b),('reduce+scatter',reduce+scatter,2*L*a+(L+q)*n*b+L*n*c),('tree allreduce',reduce+bcast,2*L*a+2*L*n*b+L*n*c),('ring allgather',ag,(p-1)*a+q*n*b),('ring reduce-scatter',rs,(p-1)*a+q*n*(b+c)),('ring allreduce',rs+ag,2*(p-1)*a+2*q*n*b+q*n*c),('large bcast',scatter+ag,(L+p-1)*a+2*q*n*b),('large reduce',rs+scatter,(L+p-1)*a+2*q*n*b+q*n*c)]
    for name,x,y in formulas:eq(f'16 {name} p{p}',x,y)
ring=[r[:] for r in A];expected_values=[[4,5,10,15],[18,12,14,24],[26,25,24,27]]
for s in range(3):
    msgs=[(r,(r+1)%4,(r-s-1)%4,ring[r][(r-s-1)%4]) for r in range(4)]
    eq(f'16 ring round{s+1} sent values',[m[3] for m in msgs],expected_values[s])
    for r,d,j,v in msgs:ring[d][j]+=v
eq('16 ring complete owned blocks',[ring[r][r] for r in range(4)],[28,32,36,40])
blocks=[{r:ring[r][r]} for r in range(4)];last=[r for r in range(4)]
for s in range(3):
    messages=[(r,(r+1)%4,last[r],blocks[r][last[r]]) for r in range(4)]
    for r,d,j,v in messages:blocks[d][j]=v
    last=[(r-s-1)%4 for r in range(4)]
for r in range(4):eq(f'16 ring allgather rank{r}',[blocks[r][j] for j in range(4)],[28,32,36,40])
nb=16*2**20/(8*2**30)*1e6
eq('16 n/B us',nb,1953.125);eq('16 ring us',6*50+1.5*nb,3229.6875);eq('16 tree us',4*50+4*nb,8012.5)
eq('16 ring per rank MiB',1.5*16,24.);eq('16 total MiB',2*(4-1)*16,96)
threshold=(7-3)*5/((3-7/8)*.01)
eq('16 crossing threshold bytes',threshold,941.1764705882352);eq('16 crossing multiple8',math.ceil(threshold/8)*8,944)
eq('16 fitted beta ns/B',(110-30)/(5000-1000)/2*1000,10.);eq('16 fitted alpha us',(30-1000*.02)/2,5.)
eq('16 anomaly percent',(145-100)/100*100,45.)
# 17 derivatives by finite differences, gradient weights, tensor slices, memory/time.
x,y,w=2.,6.,1.;loss=lambda w:.5*(w*x-y)**2;grad=(w*x-y)*x
h=1e-5;deriv=(loss(w+h)-loss(w-h))/(2*h)
eq('17 analytic gradient',grad,-8.);eq('17 finite difference derivative',round(deriv,7),-8.)
eq('17 updated weight',w-.1*grad,1.8);eq('17 new loss',loss(1.8),2.88);eq('17 large step loss',loss(9),72.)
gradient=[(4*a+12*b)/16 for a,b in zip([2,4],[6,0])]
eq('17 weighted gradient',gradient,[5.,1.]);eq('17 updated vector',[1-.1*x for x in gradient],[.5,.9])
eq('17 gradient MB',10**8*4/10**6,400.);eq('17 ring perrank MB',2*7/8*400,700.);eq('17 ring total MB',8*700,5600);eq('17 PS traffic MB',2*8*400,6400)
W=[[1,4],[5,2]];X=[2,3];output=[sum(X[k]*W[k][j] for k in range(2)) for j in range(2)]
eq('17 matmul',output,[17,14]);eq('17 row partials',[[X[i]*v for v in W[i]] for i in range(2)],[[2,8],[15,6]])
p,m,tf,tb=4,8,2,3;busy=m*(tf+tb);idle=(p-1)*(tf+tb);total=busy+idle
for name,a,e in [('work ms',busy,40),('idle ms',idle,15),('total ms',total,55),('idle/work percent',idle/busy*100,37.5),('idle/total percent',idle/total*100,27.27272727272727)]:eq('17 pipeline '+name,a,e)
eq('17 batching throughput',8/.03,266.6666666666667);eq('17 last token ms',180+(21-1)*30,780)
eq('17 KV bytes/token',2*32*8*128*2,131072);eq('17 KV bytes/request',2*32*8*128*2*8192,2**30)
eq('17 KV transfer ms',512*2**20/(8*2**30)*1000,62.5);eq('17 EP dispatch bytes',1000*2*1024*2,4096000)
eq('17 PD bottleneck',min(2*4,6),6)
# Final review: ordinary modulo expansion and Homework 6 shifted ring indexing.
for N in range(2,17):
    domain=range(N*(N-1))
    moved=sum(x%(N-1)!=x%N for x in domain)
    eq(f'10 modulo expansion N={N}',F(moved,len(domain)),F(N-1,N))
eq('10 nearest rank percentile',math.ceil(.999*10000),9990)
for p in (2,4,8):
    values=[[r*p+j+1 for j in range(p)] for r in range(p)]
    totals=[sum(values[r][j] for r in range(p)) for j in range(p)]
    for step in range(p-1):
        messages=[((r+1)%p,(r-step)%p,values[r][(r-step)%p]) for r in range(p)]
        for dest,j,v in messages: values[dest][j]+=v
    for r in range(p):
        eq(f'16 homework shifted ring p={p} r={r}',values[r][(r+1)%p],totals[(r+1)%p])
    known=[{(r+1)%p:values[r][(r+1)%p]} for r in range(p)]
    for step in range(p-1):
        messages=[((r+1)%p,(r+1-step)%p,known[r][(r+1-step)%p]) for r in range(p)]
        for dest,j,v in messages: known[dest][j]=v
    for r in range(p):eq(f'16 homework shifted allgather p={p} r={r}',[known[r][j] for j in range(p)],totals)
eq('16 unit example us',5+1000/1e9*1e6,6.)
eq('16 scatter8 critical MiB',sum([4,2,1]),7)
eq('16 scatter8 network MiB',sum([1*4,2*2,4*1]),12)

# Snapshots tie this independently recomputed evidence to exactly inspected files.
hashes={str(p.relative_to(BASE)):hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted((BASE/'chapters').glob('*.tex'))}
class Enc(json.JSONEncoder):
    def default(self,obj):
        if isinstance(obj,F):return str(obj)
        if isinstance(obj,set):return sorted(obj)
        return super().default(obj)
result={'verifier':'/root/numeric_verifier','python':sys.version,'platform':platform.platform(),'checks':checks,'passed':sum(x['passed'] for x in checks),'failed':sum(not x['passed'] for x in checks),'chapter_sha256':hashes,'limitation':'Recomputed textbook examples and formula models, not an empirical network/ML benchmark or proof of every prose claim.'}
output=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).with_name('numeric-results.json')
output.write_text(json.dumps(result,ensure_ascii=False,indent=2,cls=Enc)+'\n')
print(f"{result['passed']} passed, {result['failed']} failed; report: {output}")
sys.exit(bool(result['failed']))
