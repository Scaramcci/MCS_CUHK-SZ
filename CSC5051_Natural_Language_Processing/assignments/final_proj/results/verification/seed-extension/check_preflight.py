"""Independent supplemental-seed preflight; subprocesses are stubs, no GPU work."""
import contextlib,hashlib,io,json,os,sys,tempfile,types
from pathlib import Path
root=Path(__file__).resolve().parents[3]
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
old=read(root/'configs/experiment.json');new=read(root/'configs/seed-extension.json')
assert set(old)==set(new)
assert [k for k in old if old[k]!=new[k]]==['seeds']
assert old['seeds']==[42,2026] and new['seeds']==[3407]
expected={'run_experiment.py':'0a5d238ee6afed84fba4fa45cc5cb001c67b4a5fcdddff3203b4ead09524497e','protocol.py':'f5f69568180d111753b84e586205592e32925f2a4aaace9af201b068308aa01f'}
assert all(sha(root/'src'/p)==h for p,h in expected.items())
assert sha(root/'data/frozen.json')=='c612201c5573fef5f178696c2780d8ae423c1cbebddc00c7eb26903840dee962'
ns={'__name__':'verification'};exec(compile((root/'src/run_queue.py').read_text(),'run_queue.py','exec'),ns)
class Monitor:
    def terminate(self):pass
    def wait(self,timeout):return 0
cwd=Path.cwd();argv=sys.argv;calls=[]
fake=types.SimpleNamespace(Popen=lambda *a,**kw:Monitor(),STDOUT=-2)
ns['subprocess']=fake
try:
    with tempfile.TemporaryDirectory(dir=Path(__file__).parent) as d:
        os.chdir(d);Path('config.json').write_text(json.dumps(new))
        fake.run=lambda cmd,**kw:(calls.append(cmd) or types.SimpleNamespace(returncode=0))
        sys.argv=['run_queue.py','--prefix','verification-fixture','--config','config.json','--skip-base']
        with contextlib.redirect_stdout(io.StringIO()):ns['main']()
        assert len(calls)==12 and all(c[2]=='train' for c in calls[:6]) and all(c[2]=='evaluate' for c in calls[6:])
        assert {c[c.index('--method')+1] for c in calls[:6]}==set(new['methods'])
        assert all(c[c.index('--seed')+1]=='3407' for c in calls)
        assert all('--checkpoint' not in c for c in calls[:6]) and all('--checkpoint' in c for c in calls[6:])
        first=[c.copy() for c in calls]
        with contextlib.redirect_stdout(io.StringIO()):
            try:ns['main']()
            except FileExistsError:pass
            else:raise AssertionError('Existing queue accepted')
        assert calls==first
        calls.clear();sys.argv=['run_queue.py','--prefix','default-fixture','--config','config.json']
        with contextlib.redirect_stdout(io.StringIO()):ns['main']()
        assert len(calls)==14 and [c[c.index('--method')+1] for c in calls[-2:]]==['BASE','BASE-Q']
        for a,b in zip(first,calls[:12]):
            assert a[:a.index('--run-id')]==b[:b.index('--run-id')]
        calls.clear();fake.run=lambda cmd,**kw:(calls.append(cmd) or types.SimpleNamespace(returncode=9))
        sys.argv=['run_queue.py','--prefix','failed-fixture','--config','config.json','--skip-base']
        with contextlib.redirect_stdout(io.StringIO()):
            try:ns['main']()
            except SystemExit as e:assert e.code==9
            else:raise AssertionError('Failed queue continued')
        assert len(calls)==1
finally:os.chdir(cwd);sys.argv=argv
print(json.dumps({'status':'passed','scope':'config/hash checks and subprocess-stub queue execution; no training','config_changed_keys':['seeds'],'seed':3407,'training_jobs':6,'evaluation_jobs':6,'no_overwrite':True,'fail_fast':True,'default_baselines_retained':True,'hashes':{str(p.relative_to(root)):sha(p) for p in [root/'src/run_queue.py',root/'src/run_experiment.py',root/'src/protocol.py',root/'configs/seed-extension.json',root/'data/frozen.json']}},indent=2))
