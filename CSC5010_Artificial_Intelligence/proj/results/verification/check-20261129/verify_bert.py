from pathlib import Path
import os,sys,json,hashlib,time
ROOT=Path(__file__).resolve().parents[3];OUT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/'local_artifacts/python-deps'))
os.environ['HF_HUB_OFFLINE']='1';os.environ['HF_DATASETS_OFFLINE']='1';os.environ['DATASETS_OFFLINE']='1';os.environ['TOKENIZERS_PARALLELISM']='false'
import torch,numpy as np
from datasets import Dataset
from transformers import BertTokenizerFast,BertForSequenceClassification
from sklearn.metrics import accuracy_score,f1_score,confusion_matrix
# Deliberately use CPU and different batch size for independent inference.
torch.set_num_threads(4)
result={'executor':'/root/technical_verifier','started':time.time(),'python':sys.version,'executable':sys.executable,'venv_prefix':sys.prefix,'base_prefix':sys.base_prefix,'isolation':'fresh venv with system-site-packages; reused installed torch and project dependency directory, not full dependency reinstall','checks':{}}
assert sys.prefix!=sys.base_prefix
for task,run in [('mrpc','bert-mrpc-mirror-20261129'),('sst2','bert-sst2-20261129')]:
 ck=ROOT/'checkpoints'/run/'final';metadata=json.loads((ROOT/'results'/run/'run.json').read_text());stored=json.loads((ROOT/'results'/run/'metrics.json').read_text());saved=json.loads((ROOT/'data/predictions'/run/'predictions.json').read_text())
 paths=list((ROOT/'data/huggingface/datasets/nyu-mll___glue'/task).rglob('glue-validation.arrow'));assert len(paths)==1
 val=Dataset.from_file(str(paths[0]));train=Dataset.from_file(str(paths[0].with_name('glue-train.arrow')))
 tok=BertTokenizerFast.from_pretrained(ck,local_files_only=True);model=BertForSequenceClassification.from_pretrained(ck,local_files_only=True).eval()
 assert model.config.num_hidden_layers==4 and len(val)==metadata['counts']['validation']
 maxlen=100 if task=='mrpc' else 64;pred=[];true=[];loss=0
 with torch.no_grad():
  for i in range(0,len(val),17):
   r=val[i:i+17];fields=[r['sentence1'],r['sentence2']] if task=='mrpc' else [r['sentence']]
   inputs=tok(*fields,truncation=True,padding='max_length',max_length=maxlen,return_tensors='pt');logits=model(**inputs).logits
   pred.extend(logits.argmax(-1).tolist());true.extend(r['label']);loss+=torch.nn.functional.cross_entropy(logits,torch.tensor(r['label']),reduction='sum').item()
 metrics={'accuracy':accuracy_score(true,pred),'f1':f1_score(true,pred,zero_division=0),'loss':loss/len(true)}
 assert pred==[r['prediction'] for r in saved] and true==[r['label'] for r in saved]
 assert abs(metrics['accuracy']-stored['final_validation']['eval_accuracy'])<1e-12 and abs(metrics['f1']-stored['final_validation']['eval_f1'])<1e-12
 assert abs(metrics['loss']-stored['final_validation']['eval_loss'])<1e-5
 assert confusion_matrix(true,pred).tolist()==stored['confusion_matrix']
 for e in stored['examples']:
  r=train[e['train_index']];fields=[r['sentence1'],r['sentence2']] if task=='mrpc' else [r['sentence']]
  assert fields==e['texts'] and r['label']==e['label']
  inputs=tok(*fields,truncation=True,padding='max_length',max_length=maxlen,return_tensors='pt')
  with torch.no_grad():prediction=int(model(**inputs).logits.argmax(-1))
  assert prediction==e['prediction'] and e['correct']==(prediction==r['label'])
 assert len(stored['examples'])==5
 # Actual Arrow metadata label semantics, not copied report labels.
 labels=val.features['label'].names;assert labels==stored['label_names']
 expected=['negative','positive'] if task=='sst2' else ['not_equivalent','equivalent'];assert labels==expected
 epochs={int(r['epoch']) for r in stored['history'] if 'eval_accuracy' in r};assert epochs=={1,2}
 info={'validation_n':len(val),'metrics':metrics,'all_predictions_match':True,'practical_examples_recomputed':5,'epochs_evaluated':sorted(epochs),'label_names':labels,'checkpoint_sha256':{f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in ck.iterdir() if f.is_file()},'validation_arrow_sha256':hashlib.sha256(paths[0].read_bytes()).hexdigest(),'source_sha256':hashlib.sha256((ROOT/'src/run_bert.py').read_bytes()).hexdigest(),'training_source_matches':metadata['source_sha256']==hashlib.sha256((ROOT/'src/run_bert.py').read_bytes()).hexdigest()}
 result['checks'][task]=info;print(task,json.dumps(info),flush=True)
result['finished']=time.time();result['status']='passed';result['exit_code']=0
(OUT/'bert-results.json').write_text(json.dumps(result,indent=2))
