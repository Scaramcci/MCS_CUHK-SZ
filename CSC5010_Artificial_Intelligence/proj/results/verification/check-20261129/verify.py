"""Independent numerical and saved-result checks; writes only verifier outputs."""
from pathlib import Path
import sys,json,hashlib,ast,math,collections,random,time
import numpy as np
import torch
from scipy.stats import spearmanr
from torch.utils.data import DataLoader,TensorDataset
ROOT=Path(__file__).resolve().parents[3]
OUT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/'src'))
import run_transformer as rt
import teacher_transformer as tt
import evaluate_word2vec as ew
start=time.time();torch.set_num_threads(4)
result={'executor':'/root/technical_verifier','started':start,'checks':{},'hashes':{str(f.relative_to(ROOT)):hashlib.sha256(f.read_bytes()).hexdigest() for f in (ROOT/'src').rglob('*.py')}}
def check(name,info):
 result['checks'][name]=info;print(name,json.dumps(info,ensure_ascii=False),flush=True)
# Hand-derived per-head attention reference, bypassing implementation reshapes.
torch.manual_seed(313);layer=tt.Multi_Head_Attention(12,3,dropout=0).eval();x=torch.randn(2,7,12)
with torch.no_grad():
 actual=layer(x);q=layer.fc_Q(x);k=layer.fc_K(x);v=layer.fc_V(x);pieces=[]
 for b in range(2):
  hs=[]
  for h in range(3):
   sl=slice(h*4,(h+1)*4)
   w=torch.softmax(q[b,:,sl]@k[b,:,sl].T/math.sqrt(4),dim=-1)
   hs.append(w@v[b,:,sl])
  pieces.append(torch.cat(hs,dim=1))
 expected=layer.layer_norm(layer.fc(torch.stack(pieces))+x)
 err=(actual-expected).abs().max().item();assert err<1e-6
check('attention_reference',{'max_abs_error':err,'batches':2,'heads':3,'length':7})
# 129 records creates final batch of size 1; its deliberately large loss must count.
class Dummy(torch.nn.Module):
 def forward(self,x):return torch.nn.functional.one_hot(x[0].reshape(-1),10).float()*8
ids=torch.tensor([0]*128+[1]);labels=torch.zeros(129,dtype=torch.long)
metric,pred=rt.evaluate(Dummy(),DataLoader(TensorDataset(ids,labels),batch_size=128),'cpu')
expect=torch.nn.functional.cross_entropy(Dummy()((ids,)),labels).item()
assert len(pred)==129 and abs(metric['accuracy']-128/129)<1e-12 and abs(metric['loss']-expect)<1e-6
check('final_batch_weighted_loss',{'n':len(pred),'accuracy':metric['accuracy'],'loss':metric['loss'],'reference_loss':expect})
# Encoding length, unknown and punctuation behavior.
v={'a':0,'b':1,'<UNK>':2,'<PAD>':3}
rec=[{'text':'a,b!','label':1},{'text':'b'*40,'label':0},{'text':'?','label':0}]
a=rt.encode(rec,v,'A').tensors[0];b=rt.encode(rec,v,'B').tensors[0]
assert a.shape==b.shape==(3,32) and a[0,:4].tolist()==[0,2,1,2] and b[0,:4].tolist()==[0,1,3,3] and (b[1]==1).all() and (b[2]==3).all()
check('encoding_boundaries',{'fixed_length':32,'unknown_punctuation_padding_truncation':'passed'})
data,audit=rt.splits()
for x,y in [('train','dev'),('train','test'),('dev','test')]:
 assert not {rt.clean(r['text']) for r in data[x]}&{rt.clean(r['text']) for r in data[y]}
check('split_audit',{'counts':audit,'classes':{s:dict(collections.Counter(r['label'] for r in rs)) for s,rs in data.items()},'preprocessed_cross_split_overlap':0})
# Reload saved model and separately compute loss, labels and every prediction.
for task in ['A','B']:
 run=f'transformer-{task}-20261129';cp=ROOT/'checkpoints'/run/'final.pt'
 state=torch.load(cp,map_location='cpu',weights_only=True)
 cfg=tt.Config(str(ROOT/'data/THUCNews'),'random');cfg.device=torch.device('cpu');cfg.n_vocab=len(state['vocab'])
 model=tt.Model(cfg).eval();model.load_state_dict(state['state_dict'])
 vocab=state['vocab'];xx=[];yy=[]
 for r in data['test']:
  text=r['text'] if task=='A' else rt.clean(r['text'])
  tokens=[vocab.get(c,vocab['<UNK>']) for c in text[:32]];xx.append(tokens+[vocab['<PAD>']]*(32-len(tokens)));yy.append(r['label'])
 probs=[];total=0
 with torch.no_grad():
  for i in range(0,len(xx),91):
   logits=model((torch.tensor(xx[i:i+91]),));probs.extend(logits.argmax(1).tolist())
   total+=torch.nn.functional.cross_entropy(logits,torch.tensor(yy[i:i+91]),reduction='sum').item()
 original=json.loads((ROOT/'data/predictions'/run/'predictions.json').read_text())
 metric=json.loads((ROOT/'results'/run/'metrics.json').read_text())['test']
 assert probs==[r['prediction'] for r in original]
 accuracy=sum(x==y for x,y in zip(probs,yy))/len(yy);loss=total/len(yy)
 assert accuracy==metric['accuracy'] and abs(loss-metric['loss'])<1e-5
 mis=[json.loads(s) for s in (ROOT/'data/predictions'/run/f'task{task}.misclassified').read_text().splitlines() if s]
 assert [r['id'] for r in mis]==[r['id'] for r in original if r['prediction']!=r['label']]
 check('reload_'+run,{'accuracy':accuracy,'loss':loss,'original_loss':metric['loss'],'all_predictions_equal':True,'misclassified':len(mis),'checkpoint_sha256':hashlib.sha256(cp.read_bytes()).hexdigest(),'cpu_batch_size':91})
# Evaluate .vec files independently in float64; skip models still training.
for modelname in ['cbow','skipgram','sgns']:
 run=f'{modelname}-20261129';p=ROOT/'results'/run/'evaluation.json'
 if not p.exists():continue
 e=json.loads(p.read_text());path=ROOT/'checkpoints'/run/f'{modelname}.vec'
 with path.open() as f:
  n,d=map(int,f.readline().split());parts=[s.split() for s in f]
 words=[r[0] for r in parts];vectors=np.array([[float(v) for v in r[1:]] for r in parts],dtype=np.float64);ix={w:i for i,w in enumerate(words)}
 assert vectors.shape==(n,d) and d==64 and len(ix)==n and np.isfinite(vectors).all()
 normalized=vectors/np.maximum(np.linalg.norm(vectors,axis=1,keepdims=True),1e-12)
 eligible=np.array([not w.startswith('<') for w in words]);av=[]
 for q in e['queries']:
  if q.get('oov'):assert q['query'] not in ix;continue
  scores=normalized@normalized[ix[q['query']]];scores[~eligible]=-np.inf;scores[ix[q['query']]]=-np.inf
  ordered=np.argsort(-scores,kind='stable')[:10]
  assert [words[i] for i in ordered]==[r['word'] for r in q['neighbors']]
  assert np.allclose(scores[ordered],[r['cosine'] for r in q['neighbors']],atol=2e-6,rtol=0)
  av.append(scores[ordered].mean())
 assert len(e['queries'])==50 and abs(np.mean(av)-e['knn_grand_mean'])<2e-6
 gold=[];cos=[];oov=0
 for line in (ROOT/'data/originals/Project1or2/simlex-999.txt').read_text().splitlines():
  row=line.split()
  if len(row)<3:continue
  try:g=float(row[2])
  except ValueError:continue
  if row[0] not in ix or row[1] not in ix:oov+=1;continue
  gold.append(g);cos.append(float(normalized[ix[row[0]]]@normalized[ix[row[1]]]))
 rho=spearmanr(gold,cos).statistic
 assert len(gold)==e['simlex']['evaluated'] and oov==e['simlex']['oov'] and abs(rho-e['simlex']['spearman'])<1e-7
 allrows=json.loads((ROOT/'data/evaluations'/run/'all_analogies.json').read_text())
 assert len(allrows)==e['analogy']['evaluated'] and sum(r['correct'] for r in allrows)==e['analogy']['correct']
 for r in allrows:assert r['prediction'] not in r['words'][:3] and r['correct']==(r['prediction']==r['words'][3])
 rows=random.Random(13).sample(allrows,min(100,len(allrows)))
 for r in rows:
  aa,bb,cc,_=[ix[w] for w in r['words']];v=vectors[bb]-vectors[aa]+vectors[cc];s=normalized@v/np.linalg.norm(v);s[~eligible]=-np.inf;s[[aa,bb,cc]]=-np.inf
  assert words[int(s.argmax())]==r['prediction']
 check('vectors_'+modelname,{'shape':[n,d],'knn_queries':50,'knn_grand_mean':float(np.mean(av)),'simlex_n':len(gold),'simlex_oov':oov,'spearman':rho,'analogy_sample_independently_recomputed':len(rows),'all_analogy_exclusions_checked':len(allrows),'vector_sha256':hashlib.sha256(path.read_bytes()).hexdigest()})
# SGNS sampling law on a synthetic fixture; source classes only, no training.
sys.path.insert(0,str(ROOT/'src/word2vec'))
tree=ast.parse((ROOT/'src/word2vec/sgns.py').read_text());tree.body=[n for n in tree.body if isinstance(n,(ast.Import,ast.ImportFrom,ast.ClassDef,ast.FunctionDef))]
ns={};exec(compile(tree,'sgns-classes','exec'),ns)
obj=object.__new__(ns['SGNSDataset']);obj.n_negatives=10;obj.ns_dist=torch.tensor([1.,2.,3.,4.,5.]);torch.manual_seed(17)
_,ctx,neg=obj.collate_fn([(4,[0,1])]*2000)
assert not ((neg.unsqueeze(-1)==ctx.unsqueeze(1)).any())
counts=torch.bincount(neg.reshape(-1),minlength=5).float()/neg.numel();expected=torch.tensor([0,0,3/12,4/12,5/12])
assert torch.max(torch.abs(counts-expected))<0.02
check('sgns_conditional_sampling',{'draws':neg.numel(),'frequencies':counts.tolist(),'expected':expected.tolist(),'excluded_positive_contexts':True})
result['finished']=time.time();result['status']='passed';result['exit_code']=0
(OUT/'results.json').write_text(json.dumps(result,indent=2,ensure_ascii=False))
