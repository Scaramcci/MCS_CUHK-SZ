"""Teacher BERT-mini experiments, updated for Transformers 4.57 / Datasets 4."""
import argparse, hashlib, json, os, sys, time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
local=ROOT/'local_artifacts/python-deps'
if local.exists():sys.path.insert(0,str(local))
os.environ['HF_HOME']=str(ROOT/'data/huggingface')
os.environ['HF_HUB_DISABLE_IMPLICIT_TOKEN']='1'
os.environ['HF_HUB_DISABLE_XET']='1'
os.environ['TOKENIZERS_PARALLELISM']='false'
import numpy as np
import torch
import datasets,transformers
from datasets import load_dataset
from transformers import BertTokenizerFast,BertForSequenceClassification,TrainingArguments,Trainer,set_seed
from sklearn.metrics import accuracy_score,f1_score,confusion_matrix

def compute_metrics(p):
    logits,labels=p;pred=np.argmax(logits,axis=1)
    return {'accuracy':accuracy_score(labels,pred),'f1':f1_score(labels,pred,zero_division=0)}

def main():
    p=argparse.ArgumentParser();p.add_argument('task',choices=['mrpc','sst2']);p.add_argument('--run-id',required=True);a=p.parse_args()
    out=ROOT/'results'/a.run_id;out.mkdir(parents=True,exist_ok=False)
    ck=ROOT/'checkpoints'/a.run_id;ck.mkdir(parents=True,exist_ok=False)
    metadata={'task':a.task,'seed':42,'epochs':2,'batch_size':32,'learning_rate':3e-5,'max_length':100 if a.task=='mrpc' else 64,'warmup_ratio':0.0 if a.task=='mrpc' else 0.1,'python':sys.version,'torch':torch.__version__,'transformers':transformers.__version__,'datasets':datasets.__version__,'device':torch.cuda.get_device_name(0) if torch.cuda.is_available() else 'cpu','command':sys.argv,'started':time.time(),'source_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),'model':'prajjwal1/bert-mini','dataset':'nyu-mll/glue'}
    (out/'run.json').write_text(json.dumps(metadata,indent=2));print(json.dumps(metadata,indent=2),flush=True)
    set_seed(42);torch.set_num_threads(4)
    try:
        dataset=load_dataset('nyu-mll/glue',a.task,token=False)
        tokenizer=BertTokenizerFast.from_pretrained('google-bert/bert-base-uncased',token=False)
        model=BertForSequenceClassification.from_pretrained('prajjwal1/bert-mini',return_dict=True,token=False)
        metadata['model_revision']=model.config._commit_hash
        metadata['label_names']=dataset['train'].features['label'].names
        metadata['dataset_fingerprints']={s:dataset[s]._fingerprint for s in dataset}
        metadata['counts']={s:len(dataset[s]) for s in dataset}
        assert model.config.num_hidden_layers==4
        def tokenize(x):
            fields=[x['sentence1'],x['sentence2']] if a.task=='mrpc' else [x['sentence']]
            return tokenizer(*fields,truncation=True,padding='max_length',max_length=metadata['max_length'])
        encoded=dataset.map(tokenize,batched=True)
        args=TrainingArguments(output_dir=str(ck/'training'),eval_strategy='epoch',learning_rate=3e-5,per_device_train_batch_size=32,per_device_eval_batch_size=32,num_train_epochs=2,warmup_ratio=metadata['warmup_ratio'],report_to='none',save_strategy='no',logging_strategy='epoch',seed=42,data_seed=42,disable_tqdm=True)
        trainer=Trainer(model,args,train_dataset=encoded['train'],eval_dataset=encoded['validation'],processing_class=tokenizer,compute_metrics=compute_metrics)
        trainer.train();final=trainer.evaluate();trainer.save_model(str(ck/'final'));tokenizer.save_pretrained(ck/'final')
        prediction=trainer.predict(encoded['validation']);pred=prediction.predictions.argmax(-1)
        records=[{'index':i,'label':int(y),'prediction':int(v)} for i,(y,v) in enumerate(zip(prediction.label_ids,pred))]
        raw=ROOT/'data/predictions'/a.run_id;raw.mkdir(parents=True,exist_ok=True)
        (raw/'predictions.json').write_text(json.dumps(records,indent=2))
        reloaded=BertForSequenceClassification.from_pretrained(ck/'final').to('cpu').eval()
        indexes=list(range(25,30)) if a.task=='mrpc' else list(range(5))
        examples=[]
        for i in indexes:
            r=dataset['train'][i];fields=[r['sentence1'],r['sentence2']] if a.task=='mrpc' else [r['sentence']]
            inputs=tokenizer(*fields,return_tensors='pt',truncation=True,padding='max_length',max_length=metadata['max_length'])
            with torch.no_grad():v=int(reloaded(**inputs).logits.argmax(-1))
            example={'train_index':i,'texts':fields,'label':r['label'],'prediction':v,'correct':v==r['label']};examples.append(example)
        result={'final_validation':final,'history':trainer.state.log_history,'confusion_matrix':confusion_matrix(prediction.label_ids,pred).tolist(),'examples':examples,'label_names':metadata['label_names']}
        (out/'metrics.json').write_text(json.dumps(result,indent=2));print('FINAL VALIDATION',json.dumps(final),flush=True)
        print('PRACTICAL EXAMPLES (training examples, not held-out evaluation)',flush=True)
        for e in examples:print(json.dumps(e),flush=True)
        metadata.update(status='completed',exit_code=0)
    except BaseException:
        metadata.update(status='failed',exit_code=1);raise
    finally:
        metadata['finished']=time.time();(out/'run.json').write_text(json.dumps(metadata,indent=2))
if __name__=='__main__':main()
