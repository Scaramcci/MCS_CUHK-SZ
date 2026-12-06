import subprocess,os,json,hashlib,datetime,sys,zipfile,platform
from pathlib import Path
out=Path(__file__).resolve().parent;p=out.parents[2];src=p/'src/Assignment-6'
env=os.environ.copy();env.pop('PYTHONPATH',None);env['PYTEST_DISABLE_PLUGIN_AUTOLOAD']='1';env['PYTHONDONTWRITEBYTECODE']='1'
files=list((src/'collective').glob('*.py'))+[src/'network/comm.py',src/'tests/test_correctness.py']
hashes=lambda:{str(f.relative_to(src)):hashlib.sha256(f.read_bytes()).hexdigest() for f in files}
record={'executor':'/root/verifier','utc_started':datetime.datetime.now(datetime.timezone.utc).isoformat(),'python':sys.version,'platform':platform.platform(),'before':hashes(),'commands':[]}
with zipfile.ZipFile(p/'Assignment-6.zip') as z:
 record['teacher_unchanged']={f:hashlib.sha256(z.read('Assignment-6/'+f)).hexdigest()==hashlib.sha256((src/f).read_bytes()).hexdigest() for f in ['network/comm.py','tests/test_correctness.py','benchmark/run_benchmark.py','benchmark/ping_pong.py','benchmark/fit_pingpong.py','benchmark/plot.py']}
for name,cmd in [('teacher',[sys.executable,'-m','pytest','tests/test_correctness.py','-v']),('extended',[sys.executable,str(out/'extended.py')])]:
 with (out/(name+'.txt')).open('w') as f:r=subprocess.run(cmd,cwd=src,env=env,stdout=f,stderr=subprocess.STDOUT)
 record['commands'].append({'command':cmd,'cwd':str(src),'exit_code':r.returncode,'log':name+'.txt'})
 print(name,r.returncode,flush=True);print((out/(name+'.txt')).read_text()[-1200:],flush=True)
record['after']=hashes();record['utc_finished']=datetime.datetime.now(datetime.timezone.utc).isoformat()
(out/'run.json').write_text(json.dumps(record,indent=2))
