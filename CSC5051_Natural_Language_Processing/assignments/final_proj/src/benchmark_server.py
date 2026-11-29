"""Short real-data timing probe; not a formal accuracy experiment."""
import argparse
import hashlib
import importlib.metadata
import json
import os
import platform
import statistics
import time
from pathlib import Path

import torch
from datasets import load_dataset
from huggingface_hub import HfApi
from transformers import AutoModelForCausalLM, AutoTokenizer, BitsAndBytesConfig, set_seed


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--model', default='Qwen/Qwen2.5-1.5B')
    p.add_argument('--method', choices=['lora', 'qlora', 'adapter'], required=True)
    p.add_argument('--output', required=True)
    p.add_argument('--batch', type=int, default=4)
    p.add_argument('--accumulation', type=int, default=4)
    p.add_argument('--length', type=int, default=256)
    p.add_argument('--warmup', type=int, default=3)
    p.add_argument('--steps', type=int, default=15)
    args = p.parse_args()
    out = Path(args.output)
    if out.exists():
        raise FileExistsError(out)
    out.parent.mkdir(parents=True, exist_ok=True)
    set_seed(42)
    torch.set_num_threads(4)
    api = HfApi()
    revision = api.model_info(args.model).sha
    data_revision = api.dataset_info('stanfordnlp/sst2').sha
    tokenizer = AutoTokenizer.from_pretrained(args.model, revision=revision)
    tokenizer.pad_token = tokenizer.eos_token
    dataset = load_dataset('stanfordnlp/sst2', revision=data_revision, split='train[:512]')
    rows = []
    for row in dataset:
        prompt = 'Classify the sentiment as negative or positive.\nReview: ' + row['sentence'] + '\nSentiment:'
        prompt_ids = tokenizer.encode(prompt, add_special_tokens=False)
        answer = tokenizer.encode(' ' + ['negative', 'positive'][row['label']], add_special_tokens=False) + [tokenizer.eos_token_id]
        prompt_ids = prompt_ids[:args.length-len(answer)]
        ids = prompt_ids + answer
        labels = [-100]*len(prompt_ids) + answer
        mask = [1]*len(ids)
        pad = args.length-len(ids)
        rows.append((ids+[tokenizer.pad_token_id]*pad, mask+[0]*pad, labels+[-100]*pad))
    data_hash = hashlib.sha256(json.dumps(rows).encode()).hexdigest()
    batches = []
    for start in range(0, len(rows)-args.batch+1, args.batch):
        part = rows[start:start+args.batch]
        batches.append({k: torch.tensor([r[j] for r in part], device='cuda')
                        for j, k in enumerate(['input_ids', 'attention_mask', 'labels'])})
    load_start = time.perf_counter()
    kwargs = dict(revision=revision, torch_dtype=torch.bfloat16, attn_implementation='sdpa', device_map={'': 0})
    if args.method == 'qlora':
        kwargs['quantization_config'] = BitsAndBytesConfig(load_in_4bit=True, bnb_4bit_quant_type='nf4', bnb_4bit_use_double_quant=True, bnb_4bit_compute_dtype=torch.bfloat16)
    model = AutoModelForCausalLM.from_pretrained(args.model, **kwargs)
    model.config.use_cache = False
    modules = ['q_proj', 'k_proj', 'v_proj', 'o_proj', 'gate_proj', 'up_proj', 'down_proj']
    lora_budget = sum(8*(m.in_features+m.out_features) for n, m in model.named_modules()
                      if n.split('.')[-1] in modules)
    if args.method in ['lora', 'qlora']:
        from peft import LoraConfig, get_peft_model, prepare_model_for_kbit_training
        if args.method == 'qlora':
            model = prepare_model_for_kbit_training(model, use_gradient_checkpointing=False)
        model = get_peft_model(model, LoraConfig(r=8, lora_alpha=16, lora_dropout=0.0,
                         target_modules=modules, task_type='CAUSAL_LM', bias='none'))
    else:
        import adapters
        adapters.init(model)
        h = model.config.hidden_size
        layers = model.config.num_hidden_layers
        width = max(1, round((lora_budget/layers-h)/(2*h+1)))
        # SeqBnConfig inserts one bottleneck after FFN; report actual count.
        cfg = adapters.SeqBnConfig(reduction_factor=h/width, non_linearity='relu')
        model.add_adapter('probe', config=cfg)
        model.train_adapter('probe')
        model.to('cuda')  # Newly inserted adapter modules initially reside on CPU.
    model.gradient_checkpointing_enable(gradient_checkpointing_kwargs={'use_reentrant': False})
    model.enable_input_require_grads()
    trainable = [p for p in model.parameters() if p.requires_grad]
    count = sum(p.numel() for p in trainable)
    optimizer = torch.optim.AdamW(trainable, lr=1e-4)
    torch.cuda.synchronize()
    load_seconds = time.perf_counter()-load_start
    model.train()
    times, losses = [], []
    for step in range(args.warmup+args.steps):
        if step == args.warmup:
            torch.cuda.reset_peak_memory_stats()
        torch.cuda.synchronize()
        t = time.perf_counter()
        optimizer.zero_grad(set_to_none=True)
        loss_sum = 0.0
        for micro in range(args.accumulation):
            batch = batches[(step*args.accumulation+micro) % len(batches)]
            with torch.autocast('cuda', dtype=torch.bfloat16):
                loss = model(**batch).loss/args.accumulation
            if not torch.isfinite(loss):
                raise RuntimeError('Nonfinite loss')
            loss.backward()
            loss_sum += float(loss.detach())
        grad = torch.nn.utils.clip_grad_norm_(trainable, 1.0)
        if not torch.isfinite(grad):
            raise RuntimeError('Nonfinite gradient')
        optimizer.step()
        torch.cuda.synchronize()
        elapsed = time.perf_counter()-t
        if step >= args.warmup:
            times.append(elapsed)
            losses.append(loss_sum)
        print(json.dumps({'step': step, 'seconds': elapsed, 'loss': loss_sum}), flush=True)
    peak = torch.cuda.max_memory_allocated()/2**30
    reserved = torch.cuda.max_memory_reserved()/2**30
    model.eval()
    eval_times = []
    with torch.inference_mode(), torch.autocast('cuda', dtype=torch.bfloat16):
        for batch in batches[:6]:
            # Remove the answer: this timing probe uses a generic short prompt.
            inputs = tokenizer(['Classify sentiment: This movie is good.\nSentiment:']*args.batch, return_tensors='pt', padding=True).to('cuda')
            torch.cuda.synchronize()
            t = time.perf_counter()
            model.generate(**inputs, max_new_tokens=4, do_sample=False, use_cache=True, pad_token_id=tokenizer.pad_token_id)
            torch.cuda.synchronize()
            eval_times.append(time.perf_counter()-t)
    result = dict(config=vars(args), model_revision=revision, dataset_revision=data_revision,
        input_sha256=data_hash, script_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        gpu=torch.cuda.get_device_name(), cuda=torch.version.cuda, python=platform.python_version(),
        versions={x: importlib.metadata.version(x) for x in ['torch','transformers','peft','adapters','bitsandbytes','datasets','accelerate']},
        trainable_parameters=count, uniform_lora_budget=lora_budget, load_seconds=load_seconds,
        step_seconds=times, step_mean=statistics.mean(times), step_std=statistics.stdev(times),
        window_means=[statistics.mean(times[i:i+5]) for i in range(0,len(times),5)],
        peak_allocated_gib=peak, peak_reserved_gib=reserved, losses=losses,
        eval_seconds_per_example=statistics.mean(eval_times[1:])/args.batch,
        notes='Timing probe only; fixed padded length; evaluation uses synthetic short prompts, not accuracy. No full fine-tuning or independent verification.')
    out.write_text(json.dumps(result, indent=2)+'\n')
    print('RESULT '+json.dumps(result), flush=True)


if __name__ == '__main__':
    main()
