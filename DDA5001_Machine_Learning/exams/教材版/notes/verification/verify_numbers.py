"""Independent arithmetic/gradient checks for the textbook; no course experiments."""
from pathlib import Path
import hashlib, json, math, platform, re, sys
from datetime import datetime, timezone
import numpy as np

BASE=Path(__file__).resolve().parents[2]
OUT=Path(__file__).resolve().parent
checks=[]
def check(name, actual, expected, atol=1e-9):
    a=np.asarray(actual,dtype=float);e=np.asarray(expected,dtype=float)
    checks.append(dict(name=name, actual=a.tolist(), expected=e.tolist(), tolerance=atol,
        passed=bool(a.shape==e.shape and np.allclose(a,e,atol=atol,rtol=0))))
def fd(f, x, eps=1e-6):
    x=np.array(x,dtype=float);g=np.zeros_like(x)
    for ix in np.ndindex(x.shape):
        a=x.copy();b=x.copy();a[ix]+=eps;b[ix]-=eps
        g[ix]=(f(a)-f(b))/(2*eps)
    return g

def softmax(z):
    z=z-np.max(z,axis=-1,keepdims=True);e=np.exp(z)
    return e/e.sum(axis=-1,keepdims=True)

# Chapters 1-4: all concrete numerical models and matrix examples.
x=np.array([0.,1,2]);y=np.array([1.,2,2]);X=np.column_stack([np.ones(3),x])
check('01 candidate A SSE',np.sum((1+x-y)**2),1)
check('01 candidate B SSE',np.sum((1+.5*x-y)**2),.25)
check('01 classification score used as regression SSE',np.sum((x-.5-y)**2),4.75)
A=np.array([[1.,2],[3,4]]);B=np.array([[2.,0],[1,-1]])
D=np.array([[2.,1],[0,2],[1,0]])
check('02 Xw',D@np.array([3,-1]),[5,-2,3]);check('02 XW',D@np.array([[3,1],[-1,2]]),[[5,4],[-2,4],[3,1]])
check('02 AB',A@B,[[4,-2],[10,-4]])
check('02 outer product decomposition',sum(np.outer(A[:,j],B[j]) for j in range(2)),A@B)
check('02 Frobenius square',np.linalg.norm(A)**2,30)
check('02 norms', [np.linalg.norm([-3,4],q) for q in [1,2,np.inf]],[7,5,4])
check('02 dot vs elementwise',np.dot([2,3],[4,5]),23)
check('03 finite difference introductory slope',((.1-2)**2-4)/.1,-3.9)
check('03 sample chain gradient',fd(lambda w:(2*w-5)**2/2,np.array(1.)),-6,1e-8)
check('03 Taylor exact remainder',1.1**2+4*.9**2-4.4,.05)
M=np.array([[1.,2],[0,3]]);z=np.array([1.,2])
check('03 nonsymmetric quadratic',fd(lambda t:t@M@t,z),[6,14],1e-7)
theta=np.linalg.lstsq(X,y,rcond=None)[0]
check('04 fitted coefficients',theta,[7/6,.5]);check('04 predictions',X@theta,[7/6,10/6,13/6])
check('04 residual',X@theta-y,[1/6,-2/6,1/6]);check('04 SSE',np.sum((X@theta-y)**2),1/6)
check('04 MSE',np.mean((X@theta-y)**2),1/18);check('04 new input prediction',[1,1.5]@theta,23/12)
check('04 normal system',X.T@X,[[3,3],[3,5]]);check('04 RHS',X.T@y,[5,6])
check('04 duplicated columns null vector',np.array([[1,2],[2,4],[3,6]])@np.array([2,-1]),[0,0,0])
check('04 minimum norm underdetermined',np.linalg.pinv(np.array([[1.,2]]))@np.array([5.]),[1,2])
# 5 perceptron and pocket, deterministic traces.
points=np.column_stack([np.ones(4),[-2,-1,1,2]]);labels=np.array([-1,-1,1,1]);w=np.zeros(2);updates=0
for p,t in zip(points,labels):
    if (1 if p@w>=0 else -1)!=t:w+=t*p;updates+=1
check('05 perceptron weights',w,[-1,2]);check('05 updates',updates,1);check('05 next scan predictions',np.where(points@w>=0,1,-1),labels)
check('05 convergence bound',max(np.sum(points**2,axis=1)),5)
points=np.array([[1.,0,0],[1,0,0],[1,0,0],[1,1,0]]);labels=np.array([1,-1,1,-1]);w=np.zeros(3);trace=[]
for i in [1,2,3,0]:
    if (1 if points[i]@w>=0 else -1)!=labels[i]:w+=labels[i]*points[i]
    trace.append(np.sum(np.where(points@w>=0,1,-1)!=labels))
check('05 pocket trace errors',trace,[2,2,2,1]);check('05 pocket candidate',w,[0,-1,0])
# 6-7 probability, likelihood, robust losses.
check('06 unconditional/conditional frequencies',[40/100,30/40,30/40],[.4,.75,.75])
Z=np.array([[1.,2],[3,4]]);Zc=Z-Z.mean(0);check('06 covariance /n',Zc.T@Zc/2,[[1,1],[1,1]])
check('06 affine variance',np.array([1,2])@np.eye(2)@np.array([1,2]),5)
check('07 likelihood comparison',[.5**2*.5,(2/3)**2/3],[1/8,4/27])
check('07 MLE and unbiased variance',[np.sum((X@theta-y)**2)/3,np.sum((X@theta-y)**2)/(3-2)],[1/18,1/6])
check('07 mean and median',[np.mean([1,2,100]),np.median([1,2,100])],[103/3,2])
H=np.array([[1.,2],[1,-1],[1,.3]]);hy=np.array([2.,-1,.7]);hw=np.array([.2,-.1]);mu=.7
huber=lambda r:np.where(abs(r)>=mu,abs(r),r*r/(2*mu)+mu/2)
check('07 smoothed L1 gradient',fd(lambda w:sum(huber(H@w-hy)),hw),H.T@np.clip((H@hw-hy)/mu,-1,1),1e-7)
# 8 CE and all parameters of softmax finite difference.
check('08 BCE examples',-np.log([.4,.01]),[.9163,4.6052],5e-5)
p=1/(1+np.exp(-.5));check('08 logistic updated probability/loss',[p,-np.log(p)],[.62246,.47408],5e-6)
check('08 softmax simple',softmax(np.array([np.log(2),0,0])),[.5,.25,.25])
X8=np.array([[1.,0],[1,2]]);Y8=np.eye(3)[[0,2]];T8=np.zeros((2,3));Q=softmax(X8@T8);g8=X8.T@(Q-Y8)/2
check('08 matrix gradient',g8,[[-1/6,1/3,-1/6],[1/3,1/3,-2/3]])
check('08 finite difference all 6 weights',fd(lambda t:-np.sum(Y8*np.log(softmax(X8@t)))/2,T8),g8,1e-7)
check('08 updated weights',-.3*g8,[[.05,-.1,.05],[-.1,-.1,.2]])
check('08 second sample logits',X8[1]@(-.3*g8),[-.15,-.3,.45])
z=np.array([.2,-.3,1.]);q=softmax(z)
check('08 softmax Jacobian',np.column_stack([fd(lambda zz:softmax(zz)[j],z) for j in range(3)]).T,np.diag(q)-np.outer(q,q),1e-7)
# 9-13 bounds, optimizer steps, validation, proximal.
check('09 Hoeffding',2*np.exp(-2*500*.1**2),.0000908,5e-8)
check('09 sample sizes',[math.ceil(np.log(40)/.005),math.ceil(np.log(4000)/.005)],[738,1659])
check('10 VC RHS', [800*np.log(40*((2*n)**3+1)) for n in [22000,29300]],[28611.771,29299.480],.0005)
check('11 GD heavy-ball NAG',[1-.1,1+.9*(1-1.2)-.1,(1+.9*(1-1.2))*.9],[.9,.72,.738])
check('11 Hessian PSD eigenvalues',np.linalg.eigvalsh([[2,2],[2,2]]),[0,4])
check('11 line search accepted loss',(1-.5*2)**2,0)
check('12 CV fit count',16*5,80)
check('12 Legendre exact error',1/3+1/5,8/15)
grid,weights=np.polynomial.legendre.leggauss(24)
check('12 Legendre quadrature',np.sum(weights*(grid+(3*grid**2-1)/2)**2)/2,8/15)
check('12 CV means',[np.mean([.8,1.4,.8]),np.mean([.9,.8,1])],[1,.9])
check('13 ridge coefficient',np.linalg.solve(np.array([[5.]])+2*np.eye(1),[5]),[5/7])
a=np.array([3.,-.2,.4]);prox=np.sign(a)*np.maximum(abs(a)-.5,0)
check('13 soft threshold',prox,[2.5,0,0])
check('13 ridge finite difference',fd(lambda w:np.mean((X@w-y)**2)+.4*(w@w),np.array([.1,.2])),2*X.T@(X@np.array([.1,.2])-y)/3+.8*np.array([.1,.2]),1e-7)
# 14 PCA/SVD and projection.
Xp=np.array([[1.,2,3],[1,2,3]]);xc=Xp-Xp.mean(axis=1,keepdims=True);u=np.array([1,1])/np.sqrt(2)
check('14 scatter',xc@xc.T,[[2,2],[2,2]]);check('14 coding',u@xc,[-np.sqrt(2),0,np.sqrt(2)])
check('14 reconstruction',Xp.mean(axis=1,keepdims=True)+np.outer(u,u@xc),Xp)
check('14 explained variance',[25/35*100,34/35*100],[71.43,97.14],.005)
Xp=np.array([[2.,-2,0,0],[0,0,1,-1]]);U,s,Vt=np.linalg.svd(Xp,full_matrices=False);rec=U[:,:1]@np.diag(s[:1])@Vt[:1]
check('14 nonzero reconstruction SSE',np.sum((Xp-rec)**2),2)
check('14 point MSE/coordinate MSE',[np.sum((Xp-rec)**2)/4,np.mean((Xp-rec)**2)],[.5,.25])
check('14 PCA diagram orthogonality',np.dot([2-2.8,3-1.4],[2.8,1.4]),0)
# 15 full alternating updates, fixed points and ++ probabilities.
data=np.array([0.,2,3,9]);centers=np.array([0.,3]);history=[]
for _ in range(4):
    labels=np.argmin((data[:,None]-centers[None,:])**2,axis=1)
    centers=np.array([data[labels==j].mean() for j in range(2)])
    history.append([centers.tolist(),float(sum((data-centers[labels])**2))])
check('15 centers', [h[0] for h in history],[[0,14/3],[1,6],[5/3,9],[5/3,9]])
check('15 post-update objectives',[h[1] for h in history],[86/3,20,14/3,14/3])
check('15 initial objective',sum(np.min((data[:,None]-np.array([0,3]))**2,axis=1)),37)
check('15 alternative fixed-point SSE',[sum((np.array([0,4])-2)**2)+sum((np.array([5,9])-7)**2),sum((np.array([4,5,9])-6)**2)],[16,14])
check('15 kmeans++ probabilities',data**2/sum(data**2),[0,4/94,9/94,81/94])
# 16-17 networks and full independent finite-difference backprop.
check('16 architecture parameter counts',[784*10+10,784*64+64+64*10+10],[7850,50890])
s=np.array([0,1,1,2]);check('16 XOR',np.maximum(s,0)-2*np.maximum(s-1,0),[0,1,1,0])
x=np.array([1.,2.]);V=np.eye(2);b=np.zeros(2);W=np.array([[1.,-1.],[0,0]]);c=np.zeros(2)
def unpack(t):return t[:4].reshape(2,2),t[4:6],t[6:10].reshape(2,2),t[10:]
def forward(t):
    v,b,w,c=unpack(t);h=np.maximum(v@x+b,0);z=w@h+c
    return float(np.logaddexp.reduce(z)-z[1])
t=np.concatenate([V.ravel(),b,W.ravel(),c]);p=1/(1+np.e);dz=np.array([p,-p]);da=W.T@dz
analytic=np.concatenate([np.outer(da,x).ravel(),da,np.outer(dz,x).ravel(),dz])
check('17 full 12-parameter finite difference',fd(forward,t),analytic,1e-7)
check('17 initial loss',forward(t),.3132616875,5e-11)
new=t-.1*analytic;vn,bn,wn,cn=unpack(new)
check('17 updated V',vn,[[.973105858,-.053788284],[.026894142,1.053788284]],5e-10)
check('17 updated W',wn,[[.973105858,-1.053788284],[.026894142,.053788284]],5e-10)
check('17 updated b/c',np.r_[bn,cn],[-.026894142,.026894142,-.026894142,.026894142],5e-10)
check('17 updated hidden',vn@x+bn,[.838635147,2.161364853],5e-10)
check('17 recomputed loss',forward(new),.1750087721133183,1e-12)
# Check actual prose value to avoid certifying an uncorrected document.
s17=(BASE/'chapters/17-backprop.tex').read_text()
match=re.search(r'损失(?:约)?降到\s*\$([\d.]+)',s17)
if match:check('17 printed new loss',float(match[1]),forward(new),.0005)
else:checks.append(dict(name='17 printed new loss pattern',passed=False,actual='not located'))
# 18 optimizer arithmetic and polynomial spectral identity.
check('18 SGD gradient mean',np.mean([-1,3]),1);check('18 batches ceil/floor',[math.ceil(1000/64),1000//64],[16,15])
check('18 AdaGrad scale',np.array([10.,1])/np.sqrt(np.array([100.,1])),[1,1])
m=v=0.;updates=[];states=[]
for tt,g in enumerate([2.,4],1):
    m=.9*m+.1*g;v=.99*v+.01*g*g;mh=m/(1-.9**tt);vh=v/(1-.99**tt)
    states.append([m,v,mh,vh]);updates.append(.1*mh/np.sqrt(vh))
check('18 Adam raw states',[row[:2] for row in states],[[.2,.04],[.58,.1996]])
check('18 Adam corrected second',states[1][2:],[3.05263,10.03015],5e-6)
check('18 Adam step sizes',updates,[.1,.09639],5e-6)
B=np.diag([10.,1]);u,s,vt=np.linalg.svd(B);check('18 polar direction',u@vt,np.eye(2))
coeff=(3.4445,-4.7750,2.0315);check('18 NS polynomial at one',sum(coeff),.701)
B=np.array([[1.,2,.3],[-1,.4,2.]])
Z=B/np.linalg.norm(B);u,s,vt=np.linalg.svd(Z,full_matrices=False)
for _ in range(5):
    gram=Z@Z.T;Z=coeff[0]*Z+coeff[1]*gram@Z+coeff[2]*gram@gram@Z
    s=coeff[0]*s+coeff[1]*s**3+coeff[2]*s**5
check('18 five-step NS spectral equivalence',Z,u@np.diag(s)@vt,1e-9)
# 19 convolution/pooling.
im=np.arange(1.,10).reshape(3,3);kernel=np.array([[1.,0],[0,-1]])
conv=np.array([[np.sum(im[i:i+2,j:j+2]*kernel) for j in range(2)] for i in range(2)])
check('19 convolution',conv,np.full((2,2),-4.));check('19 convolution output shape',(32+2-3)//1+1,32)
check('19 convolution parameters',(3*3*3+1)*16,448);check('19 pooling',[np.max([1,3,2,0]),np.mean([1,3,2,0])],[3,1.5])
# 20 attention and causal mask.
Q=K=np.eye(2);V=np.diag([2.,4]);scores=Q@K.T/np.sqrt(2);att=softmax(scores);out=att@V
check('20 softmax attention coefficient',att[0,0],.66976155,5e-9)
check('20 output',out,[[1.339523,1.320954],[.660477,2.679046]],5e-7)
masked=scores.copy();masked[0,1]=-np.inf
check('20 causal output',softmax(masked)@V,[[2,0],out[1].tolist()])
check('20 head parameters',3*3*12*4+12*12,576)
# 21 normalization, language model and costs.
check('21 gated FFN',6*2/(1+np.exp(-2)),10.569565,5e-7)
v=np.array([1.,3]);check('21 LayerNorm',(v-v.mean())/np.sqrt(np.mean((v-v.mean())**2)),[-1,1])
check('21 RMSNorm',v/np.sqrt(np.mean(v*v)),[1/np.sqrt(5),3/np.sqrt(5)])
probs=np.array([.5,.25,.8,.4]);nll=-np.log(probs).sum()
check('21 token NLL total/mean',[nll,nll/4],[3.218876,.804719],5e-7)
check('21 perplexity',np.exp(nll/4),2.236068,5e-7)
check('21 attention cells',[512**2,1024**2],[262144,1048576])
# 22 low-rank, truncated KL, full KL, KL finite difference, pass@k.
check('22 LoRA count',[1024**2,16*(1024+1024)],[1048576,32768]);check('22 LoRA reduction',1024**2/(16*(1024+1024)),32)
q=np.array([.6,.3,.1]);p=np.array([.2,.3,.5]);qt=q[:2]/sum(q[:2]);pt=p[:2]/sum(p[:2]);kl=sum(qt*np.log(qt/pt));full=sum(q*np.log(q/p))
check('22 truncated KL',kl,.144622,5e-7);check('22 full KL',full,.49822358195745564,1e-12)
s22=(BASE/'chapters/22-supplement.tex').read_text();match=re.search(r'完整 KL 约为\s*\$([\d.]+)',s22)
if match:check('22 printed full KL',float(match[1]),full,5e-7)
else:checks.append(dict(name='22 printed full KL pattern',passed=False,actual='not located'))
check('22 truncated KL logits gradient',fd(lambda zz:np.sum(qt*np.log(qt/softmax(zz))),np.log(p[:2])),pt-qt,1e-7)
check('22 pass at k',[1-(math.comb(3,k) if k<=3 else 0)/math.comb(4,k) for k in [1,2,4]],[.25,.5,1])
check('22 paired outcome count',[3+2,3+2,3+2+2+3],[5,5,10])


# Second-round additions: explicit new examples introduced by the author.
pts=np.array([[1.,1,0],[1,0,1]]);lab=np.array([-1,1]);ww=np.zeros(3);trace=[]
for xx,yy in zip(pts,lab):
    if (1 if xx@ww>=0 else -1)!=yy: ww+=yy*xx
    trace.append(ww.copy())
check('05 added 2D perceptron updates',trace,[[-1,-1,0],[0,-1,1]])
check('05 added 2D final scores',pts@ww,[-1,1])
pts=np.array([[1.,0,0],[1,1,0],[1,0,1]])
weights=np.array([[1.,0,0],[-1,0,0],[.5,-1,-1],[-.5,1,0],[-.5,0,1],[-.5,1,1],[.5,-1,0],[.5,0,-1]])
scores=weights@pts.T
check('10 all eight distinct labelings',len(set(map(tuple,np.sign(scores)))),8)
check('10 shattering avoids zero margin',np.min(abs(scores)),.5)
w=5/7
check('13 added Ridge components',[w,2*w,2.5*(w-1)**2,w*w,2.5*(w-1)**2+w*w],[5/7,10/7,10/49,25/49,5/7])
w=.8
check('13 added Lasso components',[w,2*w,2.5*(w-1)**2,abs(w),2.5*(w-1)**2+abs(w)],[.8,1.6,.1,.8,.9])
check('13 lambda 5 Ridge and Lasso',[5/(5+10),max(1-5/5,0)],[1/3,0])
# Independent scalar convex optimum condition at lambda=5.
check('13 Lasso zero subgradient interval contains zero',float(-5-5<=0<=-5+5),1)
Xnew=np.array([[2.,-2,0,0],[1,-1,1,-1]])
Snew=Xnew@Xnew.T;ev,vec=np.linalg.eigh(Snew);a=vec[:,-1]
if a[0]<0:a=-a
check('14 added scatter',Snew,[[8,4],[4,4]])
check('14 added characteristic roots',ev[::-1],[6+2*np.sqrt(5),6-2*np.sqrt(5)])
check('14 added rounded eigenvalues',ev[::-1],[10.472136,1.527864],5e-7)
check('14 added eigenvector',a,[.850651,.525731],5e-7)
z=a@Xnew[:,0];r=a*z
check('14 added coordinate',z,2.227033,5e-7)
check('14 added reconstruction',r,[1.894427,1.170820],5e-7)
check('14 added residual',Xnew[:,0]-r,[.105573,-.170820],5e-7)
check('14 added total reconstruction error',np.sum((Xnew-np.outer(a,a@Xnew))**2),ev[0])
check('17 added scalar BP forward',[(1*2+0),(1*2+0)**2,((1*2+0)**2-3)**2/2],[2,4,.5])
check('17 added scalar BP all weights',fd(lambda t:(t[2]*(t[0]*2+t[1])**2-3)**2/2,np.array([1.,0,1])),[8,4,4],1e-7)
# Complete Muon algorithm: custom deterministic two-step matrix instance;
# spectral implementation cross-checks the polynomial implementation.
W0=np.array([[1.,0],[0,1],[1,-1]])
gradients=[np.array([[1.,2],[0,-1],[2,.5]]),np.array([[.2,-.3],[1,0],[.5,.7]])]
moment=np.zeros_like(W0);wmat=W0.copy();wref=W0.copy()
for grad in gradients:
    moment=.95*moment+grad
    direction=grad+.95*moment
    xp=direction/np.linalg.norm(direction);uu,ss,vv=np.linalg.svd(xp,full_matrices=False)
    for _ in range(5):
        gram=xp@xp.T;xp=coeff[0]*xp+coeff[1]*gram@xp+coeff[2]*gram@gram@xp
        ss=coeff[0]*ss+coeff[1]*ss**3+coeff[2]*ss**5
    scale=np.sqrt(3/2);wmat-=.01*scale*xp;wref-=.01*scale*(uu@np.diag(ss)@vv)
check('18 added complete Muon two steps reference',wmat,wref,1e-9)
check('19 added CNN shapes',[int((28+2-3)/1+1),int((28-2)/2+1),14*14*8],[28,14,1568])
check('19 added CNN parameters',[(3*3+1)*8,1568*10+10,(3*3+1)*8+1568*10+10],[80,15690,15770])
oneatt=softmax(np.array([1.,0]))
check('20 added single query probabilities',oneatt,[.731059,.268941],5e-7)
check('20 added single query value',oneatt@np.array([10.,2]),7.848469,5e-7)
xr=np.array([1.,3]);gamma=np.array([2.,.5]);eps=1e-6
check('21 added RMSNorm general scale',gamma*xr/np.sqrt(np.mean(xr*xr)+eps),[2/np.sqrt(5+eps),1.5/np.sqrt(5+eps)])

result={'verifier':'/root/math_verifier','time_utc':datetime.now(timezone.utc).isoformat(),
 'python':sys.version,'numpy':np.__version__,'platform':platform.platform(),
 'source_hashes':{str(p.relative_to(BASE)):hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted((BASE/'chapters').glob('*.tex'))},
 'checks':checks,'count':len(checks),'passed':sum(c['passed'] for c in checks),'failed':[c['name'] for c in checks if not c['passed']]}
filename='results-'+datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S')+'.json'
(OUT/filename).write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
print(json.dumps({'output':filename,'count':result['count'],'passed':result['passed'],'failed':result['failed']},ensure_ascii=False))
sys.exit(bool(result['failed']))
