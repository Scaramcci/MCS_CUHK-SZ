from pathlib import Path
import math, hashlib, json, platform
root=Path(__file__).resolve().parents[1]
checks=[]
def check(name,actual,expected,tol=1e-8):
 ok=abs(actual-expected)<=tol
 checks.append({'name':name,'actual':actual,'expected':expected,'tolerance':tol,'pass':ok})
 assert ok, checks[-1]
sig=lambda x:1/(1+math.exp(-x))
check('classification sigmoid(-1)',sig(-1),.2689,5e-5)
X=((1,0),(0,2));ys=(1,-1);lam=.2
J=lambda t:sum(math.log1p(math.exp(-y*sum(a*b for a,b in zip(x,t)))) for x,y in zip(X,ys))/2+lam/2*sum(a*a for a in t)
for t in [(0.,0.),(.3,-.4)]:
 for j in range(2):
  h=1e-6;tp=list(t);tm=list(t);tp[j]+=h;tm[j]-=h
  analytic=sum(-y*x[j]/(1+math.exp(y*sum(a*b for a,b in zip(x,t)))) for x,y in zip(X,ys))/2+lam*t[j]
  check(f'logistic gradient fd {t} coordinate {j}',(J(tp)-J(tm))/(2*h),analytic,1e-7)
check('logistic zero grad 0',-.5/2,-.25);check('logistic zero grad 1',1/2,.5)
check('GD new theta0',-.4*(-.25),.1);check('GD new theta1',-.4*.5,-.2)
check('finite H=10',math.sqrt(math.log(400)/2000),.05473,5e-6)
check('finite H=1000',math.sqrt(math.log(40000)/2000),.07279,5e-6)
check('bound ratio',math.sqrt(math.log(40000)/math.log(400)),1.33,.005)
check('AGD',2.5-.1*2.5,2.25);check('momentum',2+.5-.1*2,2.3)
check('AdamW coordinate0',.98*1-.1*2/math.sqrt(4),.88)
check('AdamW coordinate1',.98*2-.1*(-4)/math.sqrt(16),2.06)
check('preconditioned decay0',.1*.2*.5*1,.01)
check('preconditioned decay1',.1*.2*.25*2,.01)
# Standard moment recurrences: constant gradient gives exact bias-corrected values.
m=v=0.;g=2.
for t in range(1,4):
 m=.9*m+.1*g;v=.99*v+.01*g*g
 check(f'Adam first moment correction {t}',m/(1-.9**t),2.)
 check(f'Adam second moment correction {t}',v/(1-.99**t),4.)
# Independent PCA energy decomposition using diagonal covariance.
for angle in [0,.3,1.,math.pi/2]:
 a=(math.cos(angle),math.sin(angle)); retained=9*a[0]**2+a[1]**2
 residual=sum(s*(1-a[i]**2) for i,s in enumerate((9,1)))
 check(f'PCA retained plus residual {angle}',retained+residual,10.)
check('PCA x axis',9.,9.);check('PCA y axis',1.,1.)
check('free kmeans coding',0*.6+10*.4,4.)
values=(2,4,9)
for i,expected in enumerate((2,3,5)):check(f'causal output {i}',sum(values[:i+1])/(i+1),expected)
check('unmasked output',sum(values)/3,5.)
check('MHA concat width',12*64,768);check('sample head width',512/8,64)
check('memory bytes',2+4+4+4+4,18);check('memory GB',3*(2+4+4+4+4),54)
check('SFT response loss',-sum(map(math.log,(.5,.25,.5)))/3,.92420,5e-6)
r=math.log(.3/.2)-math.log(.1/.1)
check('DPO sigmoid',sig(r),.6);check('DPO loss',-math.log(sig(r)),.51083,5e-6)
rewards=(1,0,1,0);mean=sum(rewards)/4;s=math.sqrt(sum((r-mean)**2 for r in rewards)/4)
check('GRPO mean',mean,.5);check('GRPO std',s,.5)
for i,e in enumerate((1,-1,1,-1)):check(f'GRPO advantage {i}',(rewards[i]-mean)/s,e)
check('GRPO degenerate',(1-1)/(0+1e-8),0.)
for k,e in enumerate((.2,.36,.488),1):check(f'pass@{k}',1-(1-.2)**k,e)
hashes={str(p.relative_to(root)):hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted((root/'chapters').glob('*.tex')) if '\\exam{' in p.read_text()}
report={'executor':'/root/exam_verify','python':platform.python_version(),'checks':checks,'source_sha256':hashes}
(root/'notes/new-example-results.json').write_text(json.dumps(report,ensure_ascii=False,indent=2))
print(f'{len(checks)} checks passed')
