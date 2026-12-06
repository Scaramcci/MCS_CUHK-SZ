import subprocess,sys,json,datetime,importlib.metadata,os
from pathlib import Path
os.environ.update(HF_HOME='/226040255/nlp_b9_probe/cache/hf',HF_HUB_DISABLE_XET='1',TOKENIZERS_PARALLELISM='false',OMP_NUM_THREADS='4')
Path('environment.json').write_text(json.dumps(dict(python=sys.version,executable=sys.executable,packages={n:importlib.metadata.version(n) for n in ['torch','transformers','peft','adapters','bitsandbytes','datasets','accelerate']}),indent=2))
for method in ['L-U','Q-U','A-B']:
    cmd=[sys.executable,'src/run_experiment.py','evaluate','--config','configs/seed-extension.json','--method',method,'--seed','3407','--checkpoint','checkpoints/seed-extension-v1-'+method+'-s3407','--run-id','clean-'+method+'-s3407']
    started=datetime.datetime.now(datetime.timezone.utc).isoformat()
    with open('clean-'+method+'.stdout.txt','x') as out:r=subprocess.run(cmd,stdout=out,stderr=subprocess.STDOUT)
    event=dict(command=cmd,started_utc=started,finished_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),exit_code=r.returncode)
    with open('events.jsonl','a') as out:out.write(json.dumps(event)+'\n')
    if r.returncode:raise SystemExit(r.returncode)
Path('completed.json').write_text(json.dumps(dict(status='complete',runs=3)))
