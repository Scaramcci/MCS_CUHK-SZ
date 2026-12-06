import subprocess,os,json,hashlib,datetime,sys
from pathlib import Path
out=Path(__file__).resolve().parent;p=out.parents[2];src=p/'src/Assignment-6'
env=os.environ.copy();env['PYTHONPATH']=str(out);env['PYTEST_DISABLE_PLUGIN_AUTOLOAD']='1';env['PYTHONDONTWRITEBYTECODE']='1';env['OPENBLAS_NUM_THREADS']='1'
files=list((src/'collective').glob('*.py'))+[src/'network/comm.py',src/'tests/test_correctness.py']
hashes=lambda:{str(f.relative_to(src)):hashlib.sha256(f.read_bytes()).hexdigest() for f in files}
record={'executor':'/root/verifier','utc_started':datetime.datetime.now(datetime.timezone.utc).isoformat(),'before':hashes(),'adaptation':'Verifier plugin replaces only _find_free_port with contiguous 8-port blocks 28000-31000 outside ephemeral allocation range; original teacher files unchanged.'}
cmd=[sys.executable,'-m','pytest','-p','ports_plugin','tests/test_correctness.py','-v']
with (out/'teacher-adapted.txt').open('w') as f:r=subprocess.run(cmd,cwd=src,env=env,stdout=f,stderr=subprocess.STDOUT)
record.update(command=cmd,exit_code=r.returncode,after=hashes(),utc_finished=datetime.datetime.now(datetime.timezone.utc).isoformat())
(out/'adapted-run.json').write_text(json.dumps(record,indent=2));print((out/'teacher-adapted.txt').read_text()[-1800:])
