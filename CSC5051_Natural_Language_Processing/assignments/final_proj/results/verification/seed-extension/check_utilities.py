"""Synthetic/stub utility tests; never launches training or writes real candidates."""
import contextlib,hashlib,io,json,os,subprocess,sys,tempfile,types,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3];DEST=Path(__file__).parent

def write(p,obj):p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(obj)+'\n')
def text(p,s='SYNTHETIC VERIFICATION FIXTURE'):p.parent.mkdir(parents=True,exist_ok=True);p.write_text(s)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def load(name):
    ns={'__name__':'verification'};exec(compile((ROOT/'src'/name).read_text(),name,'exec'),ns);return ns
oldcwd=Path.cwd();oldargv=sys.argv;checks=[]
try:
    with tempfile.TemporaryDirectory(dir=DEST,prefix='synthetic-util-') as temp:
        os.chdir(temp);cfg=json.loads((ROOT/'configs/experiment.json').read_text());write(Path('configs/experiment.json'),cfg)
        calls=[];ns=load('reproduce_three_seeds.py');ns['subprocess']=types.SimpleNamespace(run=lambda cmd,**kw:calls.append(cmd))
        sys.argv=['reproduce_three_seeds.py','--prefix','new-fixture'];ns['main']()
        assert len(calls)==6 and calls[0][1:]==['src/run_queue.py','--prefix','new-fixture-initial']
        assert '--skip-base' in calls[1] and calls[1][calls[1].index('--config')+1]=='configs/seed-extension.json'
        manifest=json.loads(Path('configs/new-fixture-manifest.json').read_text());assert len(manifest['runs'])==18 and len({(r['method'],r['seed']) for r in manifest['runs']})==18
        before=Path('configs/new-fixture-manifest.json').read_bytes()
        try:ns['main']()
        except FileExistsError:pass
        else:raise AssertionError('manifest overwritten')
        assert len(calls)==6 and Path('configs/new-fixture-manifest.json').read_bytes()==before
        calls.clear();Path('results/existing-initial-queue').mkdir(parents=True);sys.argv=['reproduce_three_seeds.py','--prefix','existing']
        try:ns['main']()
        except FileExistsError:pass
        else:raise AssertionError('queue overwritten')
        assert not calls
        def fail(cmd,**kw):calls.append(cmd);raise subprocess.CalledProcessError(9,cmd)
        ns['subprocess']=types.SimpleNamespace(run=fail);sys.argv=['reproduce_three_seeds.py','--prefix','failed']
        try:ns['main']()
        except subprocess.CalledProcessError:pass
        else:raise AssertionError('failure ignored')
        assert len(calls)==1;checks.append('reproducer new-prefix mapping, nonoverwrite and failure stop')
        # Replay a non-default prefix/seed, with real content hashing.
        run='custom-extension-L-U-s3407';rawpath=Path(f'results/raw/{run}-eval/test.json');metapath=Path(f'results/{run}-eval/metrics.json')
        write(Path('data/frozen.json'),{'test':[dict(id=17,text='synthetic review only',label=1)]});write(rawpath,[dict(id=17,gold=1,prediction=1,output='positive')]);write(metapath,dict(data_sha256=sha(Path('data/frozen.json'))))
        summary={'prefix':'custom','seeds':[42,2026,3407],'methods':[dict(method='L-U',runs=[dict(seed=3407,run=run)])],'inputs_sha256':{str(p):sha(p) for p in [rawpath,metapath]}}
        write(Path('results/summary/summary.json'),summary);sys.argv=['replay_prediction.py','--seed','3407','--id','17'];buf=io.StringIO()
        with contextlib.redirect_stdout(buf):load('replay_prediction.py')['main']()
        assert 'seed: 3407' in buf.getvalue() and 'Correct: True' in buf.getvalue();checks.append('3407 replay resolves actual summary run')
        # Package a complete fake lightweight layout using non-formal-v1 prefixes.
        methods=[]
        for method in cfg['methods']:
            records=[]
            for seed in [42,2026,3407]:
                prefix='custom-extension' if seed==3407 else 'custom-initial';rid=f'{prefix}-{method}-s{seed}';records.append(dict(seed=seed,run=rid))
                for name in ['metrics.json','budget.json','train.jsonl','order-epoch0.json','order-epoch1.json','checkpoint-hashes.json']:text(Path('results')/rid/name)
                for name in ['metrics.json','budget.json']:text(Path('results')/(rid+'-eval')/name)
            methods.append(dict(method=method,runs=records))
        baselines=[dict(method=m,run=f'custom-initial-{m}-s42-eval') for m in ['BASE','BASE-Q']]
        for m in baselines:
            for name in ['metrics.json','budget.json']:text(Path('results')/m['run']/name)
        write(Path('results/summary/summary.json'),dict(seeds=[42,2026,3407],methods=methods,base=baselines))
        for prefix in ['custom-initial','custom-extension']:
            for name in ['plan.json','events.jsonl']:text(Path('results')/(prefix+'-queue')/name)
        for path in ['report/report.pdf','report/poster.pdf','report/presentation-script.md','report/report.tex','REPRODUCING.md','results/server-probe-20261129/requirements-frozen.txt','results/seed-extension-preflight/requirements-metadata.txt','results/data-manifest.json','src/example.py','tests/example.py']:text(Path(path))
        sys.argv=['package_submission.py','--version','synthetic-v1']
        with contextlib.redirect_stdout(io.StringIO()):load('package_submission.py')['main']()
        package=Path('submission/synthetic-v1');manifest=json.loads((package/'SHA256SUMS.json').read_text())
        assert all(sha(package/p)==h for p,h in manifest.items())
        assert all(f"reproducibility/results/{m['run']}/metrics.json" in manifest for m in baselines)
        assert sum(p.endswith('/train.jsonl') for p in manifest)==18
        assert not any('/raw/' in p or '/checkpoints/' in p or '/data/' in p for p in manifest)
        archive=Path('submission/synthetic-v1.zip');h=sha(archive)
        try:load('package_submission.py')['main']()
        except FileExistsError:pass
        else:raise AssertionError('candidate overwritten')
        assert sha(archive)==h;checks.append('package all18 training + mapped baselines, hashes, data exclusion and nonoverwrite')
finally:os.chdir(oldcwd);sys.argv=oldargv
print(json.dumps(dict(status='passed',scope='synthetic utility fixtures and stub training; not a real submission review',checks=checks,hashes={name:sha(ROOT/'src'/name) for name in ['reproduce_three_seeds.py','replay_prediction.py','package_submission.py']}),indent=2))
