"""Independent OPD completion and backup validation, without GPU or unpickling."""
from pathlib import Path
from collections import Counter
import hashlib
import json
import math
import pickletools
import re
import struct
import tarfile
import zipfile

ROOT = Path(__file__).resolve().parents[3]
OUT = Path(__file__).resolve().parent
RUN = ROOT/'local_artifacts/run-20261205'
OPD = RUN/'booking-run/opd'

def sha(path):
    with path.open('rb') as f: return hashlib.file_digest(f,'sha256').hexdigest()
def read(path): return [json.loads(line) for line in path.read_text().splitlines() if line.strip()]

archive = RUN/'opd-backup.tar.gz'
assert sha(archive)==(RUN/'opd-backup.sha256').read_text().split()[0]
members = {}
with tarfile.open(archive) as tf:
    for entry in tf.getmembers():
        if entry.isfile():
            assert entry.name.startswith('booking-run/opd/')
            raw=tf.extractfile(entry).read()
            assert raw==(RUN/entry.name).read_bytes()
            members[entry.name]=hashlib.sha256(raw).hexdigest()
assert set(members)=={p.relative_to(RUN).as_posix() for p in OPD.rglob('*') if p.is_file()}
backup=ROOT/'checkpoints/run-20261205/opd-adapter'
files={p.relative_to(OPD/'adapter').as_posix() for p in (OPD/'adapter').rglob('*') if p.is_file()}
assert files=={p.relative_to(backup).as_posix() for p in backup.rglob('*') if p.is_file()}
for name in files: assert (backup/name).read_bytes()==(OPD/'adapter'/name).read_bytes()
training_count=0
for line in (RUN/'training-output-sha256.txt').read_text().splitlines():
    expected,name=line.split(maxsplit=1)
    assert sha(RUN/name)==expected,name
    training_count+=1

summary=json.loads((OPD/'summary.json').read_text())
panel=ROOT/'src/data/math-panel.jsonl'
ids={r['id'] for r in read(panel)}
rollouts=read(OPD/'rollouts.jsonl')
assert len(ids)==len(rollouts)==summary['steps']==160
assert {r['id'] for r in rollouts}==ids
assert summary['seed']==42 and summary['prefix_source']=='student'
assert summary['panel_sha256']==sha(panel)
assert Counter(r['finish'] for r in rollouts)==summary['endings']=={'stopped':153,'unfinished':7}
assert summary['rollout_example']==rollouts[0]
for i,(r,m) in enumerate(zip(rollouts,summary['rollouts'],strict=True),1):
    assert r['rollout_index']==i
    assert all(r[k]==v for k,v in m.items())
    assert isinstance(r['response'],str) and r['response'].strip()
    assert 0 < r['response_tokens'] <=3072
    if r['finish']=='unfinished': assert r['response_tokens']==3072
history=summary['history']
steps=[r for r in history if 'loss' in r]
assert len(steps)==160 and [r['step'] for r in steps]==list(range(1,161))
assert history[-1]['epoch']==1 and history[-1]['step']==160
for r,rollout in zip(steps,rollouts,strict=True):
    assert all(math.isfinite(v) for v in r.values() if isinstance(v,(int,float)))
    assert r['loss']==r['on_policy_loss']
    assert r['completions/on_policy_mean_length']==rollout['response_tokens']
    assert r['completions/truncated_fraction']==int(rollout['finish']=='unfinished')
    assert r['epoch']==r['step']/160
for n in (40,80,120):
    snap=RUN/f'opd-first{n}.jsonl'
    assert sha(snap)==(RUN/f'opd-first{n}.sha256').read_text().split()[0]
    assert read(snap)==rollouts[:n]
    assert snap.read_bytes()==b''.join((OPD/'rollouts.jsonl').read_bytes().splitlines(keepends=True)[:n])

with zipfile.ZipFile(OPD/'adapter/training_args.bin') as zf:
    ops=list(pickletools.genops(zf.read('training_args/data.pkl')))
def scalar(name):
    i=next(i for i,(_,value,_) in enumerate(ops) if value==name)+1
    while ops[i][0].name in ('BINPUT','LONG_BINPUT','MEMOIZE'): i+=1
    op,value,_=ops[i]
    if op.name=='NEWTRUE': return True
    if op.name=='NEWFALSE': return False
    if op.name=='NONE': return None
    assert op.name in ('BININT1','BININT2','BININT','BINFLOAT','BINUNICODE')
    return value
settings={'max_steps':160,'seed':42,'data_seed':42,'lmbda':1.0,'beta':0.0,
          'loss_top_k':128,'loss_add_tail':False,'temperature':1.0,'top_p':0.8,'top_k':20,
          'max_length':3840,'max_prompt_length':768,'max_completion_length':3072,
          'per_device_train_batch_size':1,'gradient_accumulation_steps':1,
          'learning_rate':1e-5,'warmup_steps':16,'bf16':True,'gradient_checkpointing':True}
assert all(scalar(k)==v for k,v in settings.items())
config=json.loads((OPD/'adapter/adapter_config.json').read_text())
assert config['r']==16 and config['lora_alpha']==32 and config['lora_dropout']==0
assert set(config['target_modules'])=={'q_proj','k_proj','v_proj','o_proj'}
assert config['task_type']=='CAUSAL_LM' and config['peft_type']=='LORA'
tensor=OPD/'adapter/adapter_model.safetensors'
with tensor.open('rb') as f:
    hlen=struct.unpack('<Q',f.read(8))[0]; header=json.loads(f.read(hlen)); payload=f.read()
header.pop('__metadata__',None)
assert len(header)==224
parameters=0
for name,meta in header.items():
    match=re.fullmatch(r'base_model.model.model.layers.(\d+).self_attn.(q_proj|k_proj|v_proj|o_proj).lora_([AB]).weight',name)
    assert match and 0<=int(match[1])<28 and meta['dtype']=='F32'
    assert meta['shape'][0 if match[3]=='A' else 1]==16
    start,end=meta['data_offsets']; count=math.prod(meta['shape'])
    assert end-start==4*count
    values=[v[0] for v in struct.iter_unpack('<f',payload[start:end])]
    assert all(math.isfinite(v) for v in values) and any(v!=0 for v in values)
    parameters+=count
assert sha(tensor)!=sha(RUN/'booking-run/sft/adapter/adapter_model.safetensors')
packages=dict(line.split('==',1) for line in (ROOT/'results/setup/opd-freeze.txt').read_text().splitlines() if '==' in line)
pins={'torch':'2.9.1','trl':'1.8.0','transformers':'4.57.3','datasets':'4.7.0','peft':'0.18.0',
      'accelerate':'1.16.0','safetensors':'0.8.0','huggingface-hub':'0.36.2','tokenizers':'0.22.2'}
assert all(packages[k]==v for k,v in pins.items())
result={'executor':'/root/verify_p2','scope':'OPD training completion, rollouts and backups only',
        'status':'PASS','archive_sha256':sha(archive),'archive_files':len(members),
        'backup_adapter_files':len(files),'training_output_hashes_checked':training_count,
        'steps':160,'unique_questions':len(ids),'endings':summary['endings'],
        'training_seconds':summary['training_seconds'],'peak_cuda_gib':summary['peak_cuda_gib'],
        'snapshots_verified':[40,80,120],'parameters':parameters,'tensor_count':len(header),
        'adapter_sha256':sha(tensor),'summary_sha256':sha(OPD/'summary.json'),
        'rollouts_sha256':sha(OPD/'rollouts.jsonl'),'settings':settings,'pins':pins,'file_sha256':members}
(OUT/'verification.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps({k:v for k,v in result.items() if k!='file_sha256'},indent=2))
