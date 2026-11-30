"""Synthetic aggregation boundary test, no real results are synthesized or changed."""
import argparse,ast,copy,json,sys,math
from pathlib import Path
from statistics import mean,stdev
ROOT=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT/'src'))
from protocol import parse_label
path=ROOT/'src/summarize.py';tree=ast.parse(path.read_text());main=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='main')
stop=next(i for i,n in enumerate(main.body) if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='out' for t in n.targets))
main.body=main.body[:stop]+[ast.Return(value=ast.Tuple(elts=[ast.Name(id='rows',ctx=ast.Load()),ast.Name(id='base',ctx=ast.Load())],ctx=ast.Load()))]
ast.fix_missing_locations(main)
cfg=json.loads((ROOT/'configs/experiment.json').read_text());fixtures={'configs/experiment.json':cfg,'data/frozen.json':{'test':[{'id':1,'label':1},{'id':2,'label':0}]}}
for method in cfg['methods']+['BASE','BASE-Q']:
    for seed in (cfg['seeds'] if not method.startswith('BASE') else [42]):
        run=f'formal-v1-{method}-s{seed}';raw=[dict(id=1,gold=1,prediction=1,output='positive'),dict(id=2,gold=0,prediction=0,output='negative')]
        if seed==2026:raw[1].update(prediction=1,output='positive')
        correct=sum(x['gold']==x['prediction'] for x in raw)
        fixtures[f'results/raw/{run}-eval/test.json']=raw
        fixtures[f'results/{run}/metrics.json']=dict(status='complete',mode='train',examples_seen=10000,checkpoint=run,train_seconds=60,peak_allocated_gib=5,peak_reserved_gib=6,trainable_parameters=9232384,optimizer_steps=626,training_tokens=100,response_tokens=20)
        fixtures[f'results/{run}-eval/metrics.json']=dict(status='complete',mode='evaluate',evaluated_checkpoint=run,test=dict(correct=correct,invalid=0,predictions_sha256='stub'))
for key,value in fixtures.items():
    if key.endswith('/metrics.json'):
        run=key.split('/')[1];is_eval=run.endswith('-eval');stem=run.removesuffix('-eval');method=stem.removeprefix('formal-v1-').rsplit('-s',1)[0];seed=int(stem.rsplit('-s',1)[1])
        value.update(method=method,seed=seed,config=cfg,config_sha256='stub',data_sha256='stub')
        if is_eval:
            value['test'].update(n=2,accuracy=value['test']['correct']/2)
            if method.startswith('BASE'):value['evaluated_checkpoint']=None
ns=dict(math=math,argparse=argparse,Path=Path,mean=mean,stdev=stdev,parse_label=parse_label,read=lambda p:copy.deepcopy(fixtures[str(p)]),sha=lambda p:'stub')
exec(compile(ast.Module(body=[main],type_ignores=[]),str(path),'exec'),ns)
old=sys.argv;sys.argv=['summarize.py']
try:
    rows,base=ns['main']();assert rows[0]['accuracy_mean']==75 and abs(rows[0]['accuracy_sd']-35.35533905932738)<1e-12
    print('PASS synthetic arithmetic: mean 75%, sample SD 35.3553390593 percentage points')
    checks=[('results/formal-v1-L-U-s42/metrics.json','optimizer_steps',2),('results/formal-v1-L-U-s42/metrics.json','data_sha256','WRONG'),('results/formal-v1-BASE-s42-eval/metrics.json','status','failed'),('results/formal-v1-L-U-s42-eval/metrics.json','method','L-M')]
    for key,field,bad in checks:
        original=fixtures[key][field];fixtures[key][field]=bad
        try:ns['main']()
        except AssertionError:print('PASS rejected',field)
        else:raise AssertionError('Accepted corrupted '+field)
        fixtures[key][field]=original
    key='results/formal-v1-BASE-s42-eval/metrics.json'
    fixtures[key]['test']['predictions_sha256']='WRONG'
    try:ns['main']()
    except AssertionError:print('PASS rejected baseline prediction hash')
    else:raise AssertionError('Accepted corrupted baseline hash')
finally:sys.argv=old
