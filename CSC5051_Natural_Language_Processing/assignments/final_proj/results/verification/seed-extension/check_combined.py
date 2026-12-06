"""Synthetic-only isolated full pipeline verification; no production result writes."""
import copy,hashlib,json,os,subprocess,sys,tempfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3];DEST=Path(__file__).parent
os.environ['MPLCONFIGDIR']=str(DEST/'mpl-cache')
def write(p,obj):p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(obj,indent=2)+'\n')
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
cfg=read(ROOT/'configs/experiment.json');ext=read(ROOT/'configs/seed-extension.json');manifest=read(ROOT/'configs/combined-v2.json')
assert len(manifest['runs'])==18 and len({(r['method'],r['seed']) for r in manifest['runs']})==18
assert all(r['prefix']==('seed-extension-v1' if r['seed']==3407 else 'formal-v1') for r in manifest['runs'])
results=[]
with tempfile.TemporaryDirectory(dir=DEST,prefix='synthetic-only-') as temp:
    work=Path(temp);write(work/'configs/experiment.json',cfg);write(work/'configs/seed-extension.json',ext);write(work/'configs/combined-v2.json',manifest)
    (work/'report/figures').mkdir(parents=True)
    data={'test':[dict(id=i,label=i%2,text='not good but clear '+str(i)) for i in range(4)]};write(work/'data/frozen.json',data)
    entries=manifest['runs']+[dict(method=m,seed=42,prefix='formal-v1',config='configs/experiment.json') for m in ['BASE','BASE-Q']]
    for e in entries:
        method,seed=e['method'],e['seed'];run=f"{e['prefix']}-{method}-s{seed}";config=read(work/e['config'])
        correct={42:4,2026:3,3407:2}[seed];raw=[]
        for i,gold in enumerate(data['test']):
            pred=gold['label'] if i<correct else 1-gold['label'];raw.append(dict(id=i,gold=gold['label'],prediction=pred,output=['negative','positive'][pred],truncated=False))
        rp=work/f'results/raw/{run}-eval/test.json';write(rp,raw)
        common=dict(status='complete',method=method,seed=seed,config=config,config_sha256=sha(work/e['config']),data_sha256=sha(work/'data/frozen.json'))
        train=dict(common,mode='train',optimizer_steps=626,examples_seen=10000,training_tokens=303166,response_tokens=20000,checkpoint='checkpoints/'+run,train_seconds={42:600,2026:1200,3407:2700}[seed],peak_allocated_gib=7,peak_reserved_gib=8,trainable_parameters=9249716 if method=='A-B' else 9232384)
        write(work/f'results/{run}/metrics.json',train)
        (work/f'results/{run}/train.jsonl').write_text(''.join(json.dumps(dict(step=i,loss=1/i))+'\n' for i in range(1,627)))
        metric=dict(common,mode='evaluate',evaluated_checkpoint=None if method.startswith('BASE') else 'checkpoints/'+run,test=dict(n=4,correct=correct,invalid=0,accuracy=correct/4,predictions_sha256=sha(rp)))
        write(work/f'results/{run}-eval/metrics.json',metric)
    def command(script='summarize.py',ok=True):
        args=[sys.executable,str(ROOT/'src'/script),'--prefix','combined-v2']
        if script=='summarize.py':args+=['--manifest','configs/combined-v2.json']
        r=subprocess.run(args,cwd=work,capture_output=True,text=True)
        assert (r.returncode==0)==ok,(script,r.stderr[-1500:])
        return r
    # Negative contracts are checked before any plots are produced.
    for name,mutate in [('duplicate_run',lambda x:x['runs'].append(copy.deepcopy(x['runs'][0]))),('missing_run',lambda x:x['runs'].pop()),('duplicate_seed',lambda x:x['seeds'].append(3407))]:
        bad=copy.deepcopy(manifest);mutate(bad);write(work/'configs/combined-v2.json',bad);command(ok=False);results.append(name+' rejected')
    write(work/'configs/combined-v2.json',manifest)
    changed=dict(ext,learning_rate=.0002);write(work/'configs/seed-extension.json',changed);command(ok=False);results.append('nonseed_config_drift rejected');write(work/'configs/seed-extension.json',ext)
    command();summary=read(work/'results/summary/summary.json')
    assert summary['seeds']==[42,2026,3407]
    assert all(r['initial_mean_minutes']==15 and r['extension_minutes']==45 for r in summary['timing_by_batch'])
    for path in ['configs/combined-v2.json','configs/experiment.json','configs/seed-extension.json']:assert summary['inputs_sha256'][path]==sha(work/path)
    results.append('batch timing initial15min/extension45min and manifest/config hashes exact')
    assert all(len(m['runs'])==3 and m['accuracy_mean']==75 and m['accuracy_sd']==25 for m in summary['methods'])
    table=(work/'report/results-table.tex').read_text();assert 'Seed 3407' in table and r'\begin{tabular}{lrrrrrrr}' in table
    for name in ['accuracy-cost.pdf','learning-curves.pdf','accuracy-seeds.pdf','accuracy-seeds.png']:
        assert (work/'report/figures'/name).stat().st_size>1000
    # Inspect saved PDFs/text and actual axes by replaying the module with a save hook.
    import matplotlib.pyplot as plt
    from matplotlib.figure import Figure
    save=Figure.savefig;checks=[]
    def inspect(fig,path,*args,**kwargs):
        if str(path).endswith('accuracy-seeds.pdf'):
            low,high=fig.axes[0].get_ylim();assert low<50 and high>100;checks.append('seed plot covers all synthetic scores')
        if str(path).endswith('accuracy-cost.pdf'):
            assert fig.axes[0].get_xlim()[0]<7<fig.axes[0].get_xlim()[1]
            assert fig.axes[1].get_xlim()[0]<25<fig.axes[1].get_xlim()[1];checks.append('cost plots cover new cost range')
        if str(path).endswith('learning-curves.pdf'):
            assert all(len(ax.lines)==3 for ax in fig.axes);checks.append('three learning curves per method')
        return save(fig,path,*args,**kwargs)
    Figure.savefig=inspect;oldcwd=Path.cwd();oldargv=sys.argv
    try:
        import contextlib,io
        os.chdir(work);sys.path.insert(0,str(ROOT/'src'));sys.argv=['summarize.py','--prefix','combined-v2','--manifest','configs/combined-v2.json']
        with contextlib.redirect_stdout(io.StringIO()):exec(compile((ROOT/'src/summarize.py').read_text(),'summarize.py','exec'),{'__name__':'__main__'})
    finally:Figure.savefig=save;os.chdir(oldcwd);sys.argv=oldargv
    results+=checks
    command('analyze_cases.py');command('analyze_format.py')
    cases=read(work/'results/summary/error-analysis.json');fmt=read(work/'results/summary/format-diagnostic.json')
    assert len(cases['paired_comparisons'])==15 and all(len(s['correct_by_seed'])==3 for s in cases['slices'])
    assert len(fmt['results'])==20 and sum(r['seed']==3407 for r in fmt['results'])==6
    results.append('analysis consumes explicit old/new run mapping, all 18 adaptations and 2 original baselines')
print(json.dumps(dict(status='passed',fixture='synthetic-only; temporary files deleted; no experimental metrics',checks=results,known_statistics='100,75,50 -> mean75/sample SD25',hashes={p:sha(ROOT/p) for p in ['src/summarize.py','src/analyze_cases.py','src/analyze_format.py','configs/combined-v2.json']}),indent=2))
