"""Six-epoch controlled A/B study of the supplied THUCNews Transformer."""
import argparse, hashlib, json, platform, random, sys, time, unicodedata
from pathlib import Path
from collections import Counter
import numpy as np
import torch
from torch import nn
from torch.utils.data import DataLoader, TensorDataset
from sklearn.metrics import accuracy_score, confusion_matrix, classification_report
from teacher_transformer import Model, Config
ROOT=Path(__file__).resolve().parents[1]

def clean(text):
    return ''.join(c for c in text if not unicodedata.category(c).startswith('P') and not c.isspace())

def splits():
    # Keep held-out test intact; remove duplicates from dev/train by cleaned text.
    # The same retained records are used in A and B; test labels never tune models.
    result={};seen=set();audit={}
    for name in ['test','dev','train']:
        path=ROOT/f'data/THUCNews/data/{name}.txt'
        records=[line.rsplit('\t',1) for line in path.read_text().splitlines() if line.strip()]
        kept=[]
        for i,(s,y) in enumerate(records):
            key=clean(s)
            if name!='test' and key in seen: continue
            seen.add(key);kept.append({'id':f'{name}:{i}','text':s,'label':int(y)})
        result[name]=kept;audit[name]={'original':len(records),'retained':len(kept),'sha256':hashlib.sha256(path.read_bytes()).hexdigest()}
    for a,b in [('train','dev'),('train','test'),('dev','test')]:
        assert not ({clean(x['text']) for x in result[a]} & {clean(x['text']) for x in result[b]})
    return result,audit

def encode(records,vocab,task):
    ids=[]
    for r in records:
        text=clean(r['text']) if task=='B' else r['text']
        seq=[vocab.get(c,vocab['<UNK>']) for c in text[:32]]
        ids.append(seq+[vocab['<PAD>']]*(32-len(seq)))
    return TensorDataset(torch.tensor(ids),torch.tensor([r['label'] for r in records]))

def evaluate(model,loader,device):
    model.eval();loss=0;ys=[];pred=[]
    with torch.no_grad():
        for x,y in loader:
            logits=model((x.to(device),));loss+=nn.functional.cross_entropy(logits,y.to(device),reduction='sum').item()
            ys.extend(y.tolist());pred.extend(logits.argmax(-1).cpu().tolist())
    return {'loss':loss/len(ys),'accuracy':accuracy_score(ys,pred),'confusion_matrix':confusion_matrix(ys,pred,labels=list(range(10))).tolist()},pred

def main():
    p=argparse.ArgumentParser();p.add_argument('--task',choices=['A','B'],required=True);p.add_argument('--run-id',required=True);a=p.parse_args()
    out=ROOT/'results'/a.run_id;out.mkdir(parents=True,exist_ok=False)
    ck=ROOT/'checkpoints'/a.run_id;ck.mkdir(parents=True,exist_ok=False)
    random.seed(42);np.random.seed(42);torch.manual_seed(42);torch.cuda.manual_seed_all(42);torch.set_num_threads(4)
    torch.backends.cudnn.deterministic=True;torch.backends.cudnn.benchmark=False
    data,audit=splits()
    counts=Counter(c for r in data['train'] for c in (clean(r['text']) if a.task=='B' else r['text']))
    vocab={c:i for i,(c,n) in enumerate(counts.most_common(10000))};vocab.update({'<UNK>':len(vocab),'<PAD>':len(vocab)+1})
    config=Config(str(ROOT/'data/THUCNews'),'random');config.n_vocab=len(vocab)
    model=Model(config).to(config.device)
    loaders={s:DataLoader(encode(data[s],vocab,a.task),batch_size=128,shuffle=s=='train') for s in data}
    metadata={'task':a.task,'seed':42,'epochs':6,'batch_size':128,'learning_rate':0.0005,'dim':300,'heads':5,'layers':2,'ffn':1024,'dropout':0.5,'max_length':32,'vocab_size':len(vocab),'splits':audit,'python':sys.version,'torch':torch.__version__,'device':str(config.device),'hardware':torch.cuda.get_device_name(0) if torch.cuda.is_available() else platform.processor(),'started':time.time(),'command':sys.argv,'source_sha256':{f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in [Path(__file__),ROOT/'src/teacher_transformer.py']}}
    (out/'run.json').write_text(json.dumps(metadata,indent=2));print(json.dumps(metadata,indent=2),flush=True)
    optimizer=torch.optim.Adam(model.parameters(),lr=config.learning_rate);history=[]
    for epoch in range(1,7):
        model.train();total=0;n=0;correct=0
        for x,y in loaders['train']:
            x=x.to(config.device);y=y.to(config.device);optimizer.zero_grad();logits=model((x,));loss=nn.functional.cross_entropy(logits,y);loss.backward();optimizer.step()
            total+=loss.item()*len(y);n+=len(y);correct+=(logits.argmax(-1)==y).sum().item()
        metrics,_=evaluate(model,loaders['dev'],config.device)
        row={'epoch':epoch,'train_loss':total/n,'train_accuracy':correct/n,'validation':metrics};history.append(row);print(json.dumps(row),flush=True)
    metrics,pred=evaluate(model,loaders['test'],config.device)
    results={'history':history,'test':metrics,'classes':config.class_list,'predictions':[dict(r,prediction=v) for r,v in zip(data['test'],pred)]}
    torch.save({'state_dict':model.state_dict(),'vocab':vocab,'task':a.task},ck/'final.pt')
    (out/'metrics.json').write_text(json.dumps({k:v for k,v in results.items() if k!='predictions'},indent=2))
    # Full sentence outputs are data and remain in the ignored local data tree.
    raw=ROOT/'data/predictions'/a.run_id;raw.mkdir(parents=True,exist_ok=True)
    (raw/'predictions.json').write_text(json.dumps(results['predictions'],ensure_ascii=False,indent=2))
    (raw/f'task{a.task}.misclassified').write_text('\n'.join(json.dumps(r,ensure_ascii=False) for r in results['predictions'] if r['label']!=r['prediction'])+'\n')
    print('TEST',json.dumps(metrics),flush=True)
    print(classification_report([r['label'] for r in data['test']],pred,target_names=config.class_list,digits=4),flush=True)
    print('CONFUSION MATRIX\n',np.array(metrics['confusion_matrix']),flush=True)
    # The teacher's five original practical examples.
    import ast,zipfile
    with zipfile.ZipFile(ROOT/'requirements/TransformerALL.zip') as z:
        tree=ast.parse(z.read('run.py').decode())
    examples=next(ast.literal_eval(node.value) for node in ast.walk(tree) if isinstance(node,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='test' for t in node.targets))
    rec=[{'text':s,'label':0} for s in examples]
    _,preds=evaluate(model,DataLoader(encode(rec,vocab,a.task),batch_size=128),config.device)
    practical=[{'text':s,'prediction':pr,'class':config.class_list[pr]} for s,pr in zip(examples,preds)]
    (raw/'examples.json').write_text(json.dumps(practical,ensure_ascii=False,indent=2))
    for r in practical:print(json.dumps(r,ensure_ascii=False),flush=True)
    metadata.update(status='completed',exit_code=0,finished=time.time());(out/'run.json').write_text(json.dumps(metadata,indent=2))
if __name__=='__main__': main()
