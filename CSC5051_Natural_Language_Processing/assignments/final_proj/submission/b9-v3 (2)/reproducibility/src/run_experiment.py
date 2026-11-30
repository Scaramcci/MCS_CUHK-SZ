"""Prepare frozen data; train, evaluate and reload the B9 models.

All generated data and weights stay under data/, results/raw/, checkpoints/.
No training starts without an explicit train or smoke subcommand.
"""
import argparse
import hashlib
import importlib.metadata
import json
import math
import platform
import random
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import torch
from transformers import AutoModelForCausalLM, AutoTokenizer, BitsAndBytesConfig, set_seed
from protocol import ATTENTION, MLP, allocation, normalize_text, parse_label


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def write_json(path, obj):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_suffix(path.suffix+'.tmp')
    temp.write_text(json.dumps(obj, indent=2, ensure_ascii=False)+'\n')
    temp.replace(path)


def read_json(path):
    return json.loads(Path(path).read_text())


def prepare(cfg):
    from datasets import load_dataset
    target = Path('data/frozen.json')
    if target.exists():
        raise FileExistsError(target)
    ds = load_dataset(cfg['dataset'], revision=cfg['dataset_revision'])
    test = [dict(id=int(r['idx']), text=r['sentence'], label=int(r['label'])) for r in ds['validation']]
    seen = {normalize_text(r['text']) for r in test}
    unique = []
    excluded = 0
    for r in ds['train']:
        key = normalize_text(r['sentence'])
        if key in seen:
            excluded += 1
            continue
        seen.add(key)
        unique.append(dict(id=int(r['idx']), text=r['sentence'], label=int(r['label'])))
    # SST-2 train contains subphrases: prevent exact overlap, document that
    # phrase-family overlap cannot be ruled out without sentence-family IDs.
    rng = random.Random(cfg['split_seed'])
    groups = [[r for r in unique if r['label'] == y] for y in [0, 1]]
    for group in groups:
        rng.shuffle(group)
    train, dev = [], []
    for group in groups:
        nt, nd = cfg['train_size']//2, cfg['dev_size']//2
        train.extend(group[:nt]); dev.extend(group[nt:nt+nd])
    rng.shuffle(train); rng.shuffle(dev)
    assert len(train) == cfg['train_size'] and len(dev) == cfg['dev_size']
    keys = [{normalize_text(r['text']) for r in x} for x in (train, dev, test)]
    assert not (keys[0]&keys[1] or keys[0]&keys[2] or keys[1]&keys[2])
    payload = dict(train=train, dev=dev, test=test)
    write_json(target, payload)
    write_json('results/data-manifest.json', dict(dataset=cfg['dataset'], revision=cfg['dataset_revision'],
        split_seed=cfg['split_seed'], excluded_training_rows=excluded, data_sha256=digest(target),
        sizes={k:len(v) for k,v in payload.items()},
        class_counts={k:[sum(r['label']==y for r in v) for y in [0,1]] for k,v in payload.items()},
        split_ids={k:[r['id'] for r in v] for k,v in payload.items()},
        note='Official validation is final test; train/dev sampled from train; normalized exact duplicates removed. No phrase-family IDs available.'))


def tokenizer_for(cfg):
    tok = AutoTokenizer.from_pretrained(cfg['model'], revision=cfg['model_revision'], local_files_only=True)
    tok.pad_token = tok.eos_token
    return tok


def encode_rows(rows, tok, cfg):
    prefix = tok.encode('Classify the sentiment as negative or positive.\nReview: ', add_special_tokens=False)
    suffix = tok.encode('\nSentiment:', add_special_tokens=False)
    answers = [tok.encode(' '+word, add_special_tokens=False)+[tok.eos_token_id] for word in ['negative','positive']]
    # Identical input truncation in training and inference, independent of gold.
    allowance = cfg['max_length']-len(prefix)-len(suffix)-max(map(len,answers))
    result = []
    for row in rows:
        text = tok.encode(row['text'], add_special_tokens=False)
        prompt = prefix+text[:allowance]+suffix
        answer = answers[row['label']]
        ids = prompt+answer
        pad = cfg['max_length']-len(ids)
        result.append(dict(id=row['id'], label=row['label'], prompt=prompt,
            input_ids=ids+[tok.pad_token_id]*pad, attention_mask=[1]*len(ids)+[0]*pad,
            labels=[-100]*len(prompt)+answer+[-100]*pad,
            real_tokens=len(ids), response_tokens=len(answer), truncated=len(text)>allowance))
    return result


def build_model(cfg, method, checkpoint=None):
    kwargs = dict(revision=cfg['model_revision'], torch_dtype=torch.bfloat16,
                  attn_implementation='sdpa', device_map={'':0}, local_files_only=True)
    if method in ('Q-U','BASE-Q'):
        kwargs['quantization_config'] = BitsAndBytesConfig(load_in_4bit=True, bnb_4bit_quant_type='nf4',
            bnb_4bit_use_double_quant=True, bnb_4bit_compute_dtype=torch.bfloat16)
    model = AutoModelForCausalLM.from_pretrained(cfg['model'], **kwargs)
    model.config.use_cache = False
    model.requires_grad_(False)
    layers = model.config.num_hidden_layers
    groups = {}
    for name, module in model.named_modules():
        if name.split('.')[-1] in ATTENTION+MLP:
            layer = int(name.split('.layers.')[1].split('.')[0])
            groups[name] = (layer, module.in_features+module.out_features)
    costs = [sum(c for n,(i,c) in groups.items() if i==0 and n.split('.')[-1] in group) for group in (ATTENTION,MLP)]
    target = layers*cfg['rank']*sum(costs)
    info = dict(method=method, target_parameters=target)
    if method.startswith('BASE'):
        info['actual_parameters'] = 0
        return model, info
    if method != 'A-B':
        from peft import LoraConfig, get_peft_model, prepare_model_for_kbit_training, PeftModel
        a,m = allocation(method, layers, *costs, rank=cfg['rank'])
        ranks = {name:(a if name.split('.')[-1] in ATTENTION else m)[i] for name,(i,c) in groups.items()}
        if method == 'Q-U':
            model = prepare_model_for_kbit_training(model, use_gradient_checkpointing=False)
        if checkpoint:
            model = PeftModel.from_pretrained(model, checkpoint, is_trainable=False)
        else:
            model = get_peft_model(model, LoraConfig(r=cfg['rank'], lora_alpha=cfg['alpha_per_rank']*cfg['rank'],
                lora_dropout=cfg['lora_dropout'], target_modules=list(ATTENTION+MLP),
                rank_pattern=ranks, alpha_pattern={n:r*cfg['alpha_per_rank'] for n,r in ranks.items()},
                bias='none', task_type='CAUSAL_LM'))
        info.update(attention_ranks=a, mlp_ranks=m, rank_pattern=ranks,
                    expected_parameters=sum(ranks[n]*c for n,(i,c) in groups.items()))
        # Assert injected shapes, not merely requested configuration.
        actual_ranks = {}
        for n,module in model.named_modules():
            if hasattr(module, 'lora_A') and 'default' in module.lora_A:
                suffix = n.removeprefix('base_model.model.')
                actual_ranks[suffix] = module.lora_A['default'].weight.shape[0]
        assert actual_ranks == ranks, (actual_ranks, ranks)
    else:
        import adapters
        adapters.init(model)
        h = model.config.hidden_size
        width = round((target/layers-h)/(2*h+1))
        if checkpoint:
            model.load_adapter(checkpoint, load_as='b9', set_active=True)
            model.requires_grad_(False)
        else:
            model.add_adapter('b9', config=adapters.SeqBnConfig(reduction_factor=h/width, non_linearity='relu'))
            model.train_adapter('b9')
        model.to('cuda')
        info.update(bottleneck_width=width, reduction_factor=h/width, insertion='one sequential bottleneck after each FFN')
    count = sum(p.numel() for p in model.parameters() if p.requires_grad)
    info['actual_parameters'] = count
    if not checkpoint:
        if method != 'A-B':
            assert count == target
            assert all('lora_' in n for n,p in model.named_parameters() if p.requires_grad)
        else:
            assert abs(count-target)/target < 0.01
            assert all('.adapters.' in n for n,p in model.named_parameters() if p.requires_grad)
        model.gradient_checkpointing_enable(gradient_checkpointing_kwargs={'use_reentrant':False})
        model.enable_input_require_grads()
    return model, info


def evaluate(model, rows, tok, cfg, destination):
    model.eval()
    records = []
    torch.cuda.synchronize(); started=time.perf_counter()
    with torch.inference_mode(), torch.autocast('cuda', dtype=torch.bfloat16):
        for start in range(0,len(rows),cfg['eval_batch']):
            part=rows[start:start+cfg['eval_batch']]
            length=max(len(r['prompt']) for r in part)
            ids=torch.tensor([[tok.pad_token_id]*(length-len(r['prompt']))+r['prompt'] for r in part], device='cuda')
            mask=torch.tensor([[0]*(length-len(r['prompt']))+[1]*len(r['prompt']) for r in part], device='cuda')
            output=model.generate(input_ids=ids,attention_mask=mask,do_sample=False,
                max_new_tokens=cfg['max_new_tokens'],use_cache=True,pad_token_id=tok.pad_token_id,
                eos_token_id=tok.eos_token_id)
            texts=tok.batch_decode(output[:,length:],skip_special_tokens=True)
            records.extend(dict(id=r['id'],gold=r['label'],prediction=parse_label(t),output=t,
                                truncated=r['truncated']) for r,t in zip(part,texts))
    torch.cuda.synchronize(); seconds=time.perf_counter()-started
    write_json(destination, records)
    return dict(n=len(records),correct=sum(r['prediction']==r['gold'] for r in records),
                accuracy=sum(r['prediction']==r['gold'] for r in records)/len(records),
                invalid=sum(r['prediction'] is None for r in records),seconds=seconds,
                predictions_sha256=digest(destination))


def provenance(cfg, config_path):
    return dict(started_utc=datetime.now(timezone.utc).isoformat(), config=cfg,
        source_hashes={p.name:digest(p) for p in Path('src').glob('*.py')},
        config_path=str(config_path),config_sha256=digest(config_path),data_sha256=digest('data/frozen.json'),
        python=platform.python_version(),torch_cuda=torch.version.cuda,gpu=torch.cuda.get_device_name(),
        gpu_before=subprocess.check_output(['nvidia-smi','--query-gpu=name,driver_version,memory.used,utilization.gpu','--format=csv'],text=True),
        packages={n:importlib.metadata.version(n) for n in ['torch','transformers','peft','adapters','bitsandbytes','datasets','accelerate']},
        command=sys.argv)


def run(cfg, args):
    set_seed(args.seed); torch.set_num_threads(cfg['torch_threads'])
    data=read_json('data/frozen.json')
    assert digest('data/frozen.json')==read_json('results/data-manifest.json')['data_sha256']
    tok=tokenizer_for(cfg)
    train=encode_rows(data['train'],tok,cfg)
    dev=encode_rows(data['dev'],tok,cfg)
    out=Path('results')/args.run_id
    if out.exists(): raise FileExistsError(out)
    out.mkdir(parents=True)
    raw=Path('results/raw')/args.run_id; raw.mkdir(parents=True,exist_ok=False)
    info=provenance(cfg,args.config);info.update(seed=args.seed,method=args.method,mode=args.command)
    write_json(out/'started.json',info)
    t=time.perf_counter();model,budget=build_model(cfg,args.method,args.checkpoint)
    torch.cuda.synchronize();info['load_seconds']=time.perf_counter()-t
    write_json(out/'budget.json',budget)
    if args.command in ('train','smoke'):
        if args.checkpoint or args.method.startswith('BASE'): raise ValueError('Invalid training arguments')
        params=[p for p in model.parameters() if p.requires_grad]
        optimizer=torch.optim.AdamW(params,lr=cfg['learning_rate'],weight_decay=cfg['weight_decay'])
        total_steps=math.ceil(len(train)/cfg['effective_batch'])*cfg['epochs']
        warmup=max(1,math.ceil(total_steps*cfg['warmup_ratio']))
        def multiplier(step):
            return (step+1)/warmup if step<warmup else max(0,(total_steps-step)/(total_steps-warmup))
        scheduler=torch.optim.lr_scheduler.LambdaLR(optimizer,multiplier)
        step=0; seconds=0.; tokens=0; response_tokens=0; examples=0; peak_allocated=0;peak_reserved=0
        log=open(out/'train.jsonl','x',buffering=1)
        for epoch in range(cfg['epochs']):
            model.train()
            order=list(range(len(train)));random.Random(args.seed+100000*epoch).shuffle(order)
            write_json(out/f'order-epoch{epoch}.json',dict(sha256=hashlib.sha256(json.dumps(order).encode()).hexdigest()))
            for start in range(0,len(order),cfg['effective_batch']):
                group=[train[i] for i in order[start:start+cfg['effective_batch']]]
                denom=sum(r['response_tokens'] for r in group)
                torch.cuda.reset_peak_memory_stats();torch.cuda.synchronize();t=time.perf_counter()
                optimizer.zero_grad(set_to_none=True);loss_value=0.
                for j in range(0,len(group),cfg['micro_batch']):
                    part=group[j:j+cfg['micro_batch']]
                    batch={k:torch.tensor([r[k] for r in part],device='cuda') for k in ('input_ids','attention_mask','labels')}
                    with torch.autocast('cuda',dtype=torch.bfloat16):
                        loss=model(**batch).loss*sum(r['response_tokens'] for r in part)/denom
                    if not torch.isfinite(loss):raise RuntimeError('Nonfinite loss')
                    loss.backward();loss_value+=loss.detach().item()
                grad=torch.nn.utils.clip_grad_norm_(params,cfg['max_grad_norm'])
                if not torch.isfinite(grad):raise RuntimeError('Nonfinite gradient')
                lr=optimizer.param_groups[0]['lr'];optimizer.step();scheduler.step()
                torch.cuda.synchronize();elapsed=time.perf_counter()-t
                seconds+=elapsed;examples+=len(group);tokens+=sum(r['real_tokens'] for r in group);response_tokens+=denom
                peak_allocated=max(peak_allocated,torch.cuda.max_memory_allocated());peak_reserved=max(peak_reserved,torch.cuda.max_memory_reserved())
                step+=1
                record=dict(step=step,epoch=epoch,loss=loss_value,lr=lr,seconds=elapsed,examples=examples,tokens=tokens)
                log.write(json.dumps(record)+'\n')
                if step%25==0:print(json.dumps(record),flush=True)
                if args.command=='smoke' and step>=2:break
            eval_rows=dev[:16] if args.command=='smoke' else dev
            metric=evaluate(model,eval_rows,tok,cfg,raw/f'dev-epoch{epoch+1}.json')
            write_json(out/f'dev-epoch{epoch+1}.json',metric)
            if args.command=='smoke':break
        log.close()
        ckpt=Path('checkpoints')/args.run_id;ckpt.mkdir(parents=True,exist_ok=False)
        if args.method=='A-B':model.save_adapter(ckpt,'b9')
        else:model.save_pretrained(ckpt)
        tok.save_pretrained(ckpt)
        write_json(out/'checkpoint-hashes.json',{p.name:digest(p) for p in ckpt.iterdir() if p.is_file()})
        info.update(train_seconds=seconds,optimizer_steps=step,examples_seen=examples,training_tokens=tokens,
            response_tokens=response_tokens,peak_allocated_gib=peak_allocated/2**30,peak_reserved_gib=peak_reserved/2**30,
            trainable_parameters=budget['actual_parameters'],checkpoint=str(ckpt),
            train_truncated=sum(r['truncated'] for r in train))
        if args.command=='train':
            assert examples==len(train)*cfg['epochs']
        else:
            # Reload is verified on dev only, never test. Same predictions required.
            del model,optimizer,scheduler,params
            import gc
            gc.collect();torch.cuda.empty_cache()
            model,_=build_model(cfg,args.method,str(ckpt))
            reloaded=evaluate(model,dev[:16],tok,cfg,raw/'reload.json')
            original=read_json(raw/'dev-epoch1.json')
            assert original==read_json(raw/'reload.json'), 'Save/reload predictions differ'
            info['reload_check']='passed: identical 16 dev predictions'
    if args.command=='evaluate':
        # Final test is accessed only in the explicit evaluate command.
        test=encode_rows(data['test'],tok,cfg)
        info['test']=evaluate(model,test,tok,cfg,raw/'test.json')
        info['evaluated_checkpoint']=args.checkpoint
    info.update(finished_utc=datetime.now(timezone.utc).isoformat(),status='complete')
    write_json(out/'metrics.json',info)
    print(json.dumps(dict(run=args.run_id,status='complete')),flush=True)


def main():
    p=argparse.ArgumentParser()
    p.add_argument('command',choices=['prepare','smoke','train','evaluate'])
    p.add_argument('--config',default='configs/experiment.json')
    p.add_argument('--method',choices=['L-U','L-A','L-M','L-L','Q-U','A-B','BASE','BASE-Q'],default='L-U')
    p.add_argument('--seed',type=int,default=42)
    p.add_argument('--run-id')
    p.add_argument('--checkpoint')
    args=p.parse_args();cfg=read_json(args.config)
    if args.command=='evaluate' and not args.method.startswith('BASE') and not args.checkpoint:
        p.error('evaluate requires --checkpoint for adapted models')
    if args.command in ('train','smoke') and (args.checkpoint or args.method.startswith('BASE')):
        p.error('train/smoke requires an adapted method without --checkpoint')
    if args.checkpoint and not Path(args.checkpoint).is_dir():
        p.error('--checkpoint must be an existing directory')
    if args.command=='evaluate' and args.method.startswith('BASE') and args.checkpoint:
        p.error('BASE evaluation cannot use --checkpoint')
    if args.command=='prepare':prepare(cfg)
    else:
        if not args.run_id or Path(args.run_id).name!=args.run_id:raise ValueError('Simple unique run ID required')
        run(cfg,args)


if __name__=='__main__':main()
