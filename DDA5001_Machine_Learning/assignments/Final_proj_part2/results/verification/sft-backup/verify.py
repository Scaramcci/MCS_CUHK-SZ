"""Independent SFT artifact/backup checks; no model execution or pickle loading."""
from pathlib import Path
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
RUN = ROOT / 'local_artifacts/run-20261205'
SFT = RUN / 'booking-run/sft'
SRC = ROOT / 'src'

def digest(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()

archive = RUN / 'sft-backup.tar.gz'
expected = (RUN / 'sft-backup.sha256').read_text().split()[0]
assert digest(archive) == expected
members = {}
with tarfile.open(archive) as tf:
    for entry in tf.getmembers():
        if entry.isfile():
            assert entry.name.startswith('booking-run/sft/')
            payload = tf.extractfile(entry).read()
            assert payload == (RUN / entry.name).read_bytes(), entry.name
            members[entry.name] = hashlib.sha256(payload).hexdigest()
local_files = {p.relative_to(RUN).as_posix() for p in SFT.rglob('*') if p.is_file()}
assert local_files == members.keys()
backup = ROOT / 'checkpoints/run-20261205/sft-adapter'
adapter_files = {p.relative_to(SFT / 'adapter').as_posix() for p in (SFT / 'adapter').rglob('*') if p.is_file()}
assert adapter_files == {p.relative_to(backup).as_posix() for p in backup.rglob('*') if p.is_file()}
for name in adapter_files:
    assert (backup / name).read_bytes() == (SFT / 'adapter' / name).read_bytes()
    assert (SFT / 'checkpoint-64' / name).read_bytes() == (SFT / 'adapter' / name).read_bytes()

summary = json.loads((SFT / 'summary.json').read_bytes())
assert {k: summary[k] for k in ('questions','steps','lr','batch','seed','thinking')} == {
    'questions':160,'steps':64,'lr':1e-5,'batch':8,'seed':42,'thinking':False}
panel = SRC / 'data/math-panel.jsonl'
assert digest(panel) == summary['panel_sha256']
rows = [json.loads(line) for line in panel.read_text().splitlines()]
assert len(rows) == len({row['id'] for row in rows}) == 160
assert max(64, math.ceil(len(rows) / 8)) == summary['steps']
assert summary['history'][-1]['step'] == 64
assert summary['trainer_metrics']['epoch'] == 64*8/160
assert all(math.isfinite(value) for row in summary['history'] for value in row.values() if isinstance(value,(int,float)))
for step in (32,64):
    state = json.loads((SFT / f'checkpoint-{step}/trainer_state.json').read_bytes())
    assert state['global_step'] == step and state['max_steps'] == 64
    assert state['epoch'] == step*8/160
    assert state['log_history'] == [row for row in summary['history'] if 'loss' in row and row['step'] <= step]

# Inspect scalar pickle opcodes without deserializing executable Python objects.
with zipfile.ZipFile(SFT / 'adapter/training_args.bin') as zf:
    ops = list(pickletools.genops(zf.read('training_args/data.pkl')))
def scalar(name):
    i = next(i for i,(_,value,_) in enumerate(ops) if value == name) + 1
    while ops[i][0].name in ('BINPUT','LONG_BINPUT','MEMOIZE'):
        i += 1
    op, value, _ = ops[i]
    if op.name == 'NEWTRUE': return True
    if op.name == 'NEWFALSE': return False
    if op.name == 'NONE': return None
    assert op.name in ('BININT1','BININT2','BININT','BINFLOAT','BINUNICODE'), (name,op.name)
    return value
settings = {'max_steps':64,'seed':42,'data_seed':42,'learning_rate':1e-5,
            'gradient_accumulation_steps':8,'per_device_train_batch_size':1,
            'bf16':True,'completion_only_loss':True,'max_length':None,
            'warmup_steps':6,'gradient_checkpointing':True}
for key,value in settings.items():
    assert scalar(key) == value, key
config = json.loads((SFT / 'adapter/adapter_config.json').read_text())
assert config['r'] == 16 and config['lora_alpha'] == 32 and config['lora_dropout'] == 0
assert set(config['target_modules']) == {'q_proj','k_proj','v_proj','o_proj'}
assert config['task_type'] == 'CAUSAL_LM' and config['peft_type'] == 'LORA'
tensor_path = SFT / 'adapter/adapter_model.safetensors'
with tensor_path.open('rb') as f:
    hlen = struct.unpack('<Q', f.read(8))[0]
    header = json.loads(f.read(hlen))
    payload = f.read()
header.pop('__metadata__',None)
assert len(header) == 28*4*2
parameters = 0
for name, metadata in header.items():
    match = re.fullmatch(r'base_model.model.model.layers.(\d+).self_attn.(q_proj|k_proj|v_proj|o_proj).lora_([AB]).weight',name)
    assert match and 0 <= int(match[1]) < 28
    assert metadata['dtype'] == 'F32'
    shape = metadata['shape']
    assert shape[0 if match[3] == 'A' else 1] == 16
    start,end = metadata['data_offsets']
    count = math.prod(shape)
    assert end-start == 4*count
    values = [x[0] for x in struct.iter_unpack('<f',payload[start:end])]
    assert all(math.isfinite(x) for x in values)
    assert any(x != 0 for x in values), name
    parameters += count
assert tensor_path.read_bytes() != (SFT/'checkpoint-32/adapter_model.safetensors').read_bytes()
checked_inputs = 0
for line in (ROOT / 'results/setup/input-sha256.txt').read_text().splitlines():
    wanted,name = line.split(maxsplit=1)
    assert digest(SRC/name) == wanted, name
    checked_inputs += 1
packages = dict(line.split('==',1) for line in (ROOT/'results/setup/sft-freeze.txt').read_text().splitlines() if '==' in line)
pins = {'torch':'2.9.1','trl':'0.25.1','transformers':'4.57.3','datasets':'4.0.0',
        'peft':'0.18.1','accelerate':'1.12.0','safetensors':'0.8.0',
        'huggingface-hub':'0.36.2','tokenizers':'0.22.2'}
assert all(packages[key] == value for key,value in pins.items())
record = {'executor':'/root/verify_p2','scope':'SFT completion and downloaded backups only',
          'archive_sha256':expected,'archive_files_verified':len(members),
          'adapter_files_verified':len(adapter_files),'input_hashes_verified':checked_inputs,
          'steps':64,'questions':160,'seed':42,'panel_sha256':digest(panel),
          'adapter_tensors':len(header),'adapter_parameters':parameters,
          'adapter_sha256':digest(tensor_path),'training_settings':settings,
          'pinned_packages':pins,'summary_sha256':digest(SFT/'summary.json'),
          'file_sha256':members,'model_hash_manifest':'results/setup/model-sha256.txt',
          'limitations':['No base-model weights downloaded or rehashed by this verifier.',
                         'No training replay or inference performed; OPD/evaluation not covered.']}
(OUT/'verification.json').write_text(json.dumps(record,indent=2)+'\n')
print(json.dumps({k:v for k,v in record.items() if k!='file_sha256'},indent=2))
print('PASS: SFT completion and local-backup consistency checks')
