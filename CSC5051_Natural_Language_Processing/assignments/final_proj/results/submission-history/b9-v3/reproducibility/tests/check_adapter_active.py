import sys,json
sys.path.insert(0,'src')
import torch
from run_experiment import read_json,build_model,tokenizer_for,encode_rows
cfg=read_json('configs/experiment.json')
m,info=build_model(cfg,'A-B')
print('ACTIVE',str(m.active_adapters),flush=True)
assert 'b9' in m.active_adapters.flatten()
r=encode_rows(read_json('data/frozen.json')['train'][:2],tokenizer_for(cfg),cfg)
b={k:torch.tensor([x[k] for x in r],device='cuda') for k in ('input_ids','attention_mask','labels')}
with torch.autocast('cuda',dtype=torch.bfloat16): loss=m(**b).loss
loss.backward()
g=[n for n,p in m.named_parameters() if p.requires_grad and p.grad is not None and p.grad.abs().sum().item()>0]
print(json.dumps({'active':str(m.active_adapters),'loss':loss.item(),'nonzero_gradient_tensors':len(g),'first':g[:4]}),flush=True)
assert len(g)>0
params=[p for p in m.parameters() if p.requires_grad]
assert all(torch.isfinite(p.grad).all() for p in params if p.grad is not None)
p=next(p for p in params if p.grad is not None and p.grad.abs().sum()>0)
before=p.detach().clone()
opt=torch.optim.AdamW(params,lr=cfg['learning_rate'])
opt.step()
changed=(p.detach()-before).abs().max().item()
assert changed>0
print('WEIGHT_MAX_CHANGE',changed,flush=True)
del m,opt,params,p
import gc
gc.collect();torch.cuda.empty_cache()
m,_=build_model(cfg,'A-B','checkpoints/smoke-v1-A-B')
print('RELOADED_ACTIVE',str(m.active_adapters),flush=True)
assert 'b9' in m.active_adapters.flatten()
