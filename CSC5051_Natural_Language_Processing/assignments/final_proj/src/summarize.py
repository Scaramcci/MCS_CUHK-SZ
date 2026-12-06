"""Recompute all scores from raw predictions; refuse incomplete formal results."""
import argparse
import hashlib
import json
import math
from pathlib import Path
from statistics import mean, stdev
from protocol import parse_label


def read(path):
    return json.loads(Path(path).read_text())


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    p=argparse.ArgumentParser();p.add_argument('--prefix',default='formal-v1');p.add_argument('--manifest');args=p.parse_args()
    cfg=read('configs/experiment.json');data=read('data/frozen.json')
    config_hash=sha('configs/experiment.json');data_hash=sha('data/frozen.json')
    manifest=read(args.manifest) if args.manifest else None
    mapping={}
    if manifest:
        assert len(manifest['seeds'])==len(set(manifest['seeds'])) and len(manifest['seeds'])>=2
        for entry in manifest['runs']:
            key=(entry['method'],entry['seed'])
            assert key not in mapping, 'Duplicate run'
            expected=read(entry['config'])
            assert {k:v for k,v in expected.items() if k!='seeds'}=={k:v for k,v in cfg.items() if k!='seeds'}
            assert entry['seed'] in expected['seeds']
            mapping[key]=entry
        assert set(mapping)=={(m,s) for m in cfg['methods'] for s in manifest['seeds']}
    def check_meta(meta, method, seed, mode):
        assert meta['status']=='complete' and meta['mode']==mode
        assert meta['method']==method and meta['seed']==seed
        entry=mapping.get((method,seed))
        expected_path=entry['config'] if entry else 'configs/experiment.json'
        assert meta['config']==read(expected_path) and meta['config_sha256']==sha(expected_path)
        assert meta['data_sha256']==data_hash
    methods=cfg['methods'];seeds=manifest['seeds'] if manifest else cfg['seeds'];rows=[];inputs={};predictions={}
    for method in methods:
        runs=[]
        for seed in seeds:
            prefix=mapping[(method,seed)]['prefix'] if manifest else args.prefix
            run=f'{prefix}-{method}-s{seed}'
            trainpath=Path('results')/run/'metrics.json'
            evalpath=Path('results')/(run+'-eval')/'metrics.json'
            rawpath=Path('results/raw')/(run+'-eval')/'test.json'
            train,evaluation,raw=read(trainpath),read(evalpath),read(rawpath)
            check_meta(train,method,seed,'train');check_meta(evaluation,method,seed,'evaluate')
            assert train['optimizer_steps']==math.ceil(cfg['train_size']/cfg['effective_batch'])*cfg['epochs']
            assert train['status']==evaluation['status']=='complete'
            assert train['mode']=='train' and evaluation['mode']=='evaluate'
            assert train['examples_seen']==cfg['train_size']*cfg['epochs']
            assert evaluation['evaluated_checkpoint']==train['checkpoint']
            assert len(raw)==len(data['test'])
            for r,gold in zip(raw,data['test']):
                assert r['id']==gold['id'] and r['gold']==gold['label']
                assert r['prediction']==parse_label(r['output'])
            correct=sum(parse_label(r['output'])==r['gold'] for r in raw)
            invalid=sum(parse_label(r['output']) is None for r in raw)
            assert correct==evaluation['test']['correct'] and invalid==evaluation['test']['invalid']
            assert evaluation['test']['n']==len(raw) and evaluation['test']['accuracy']==correct/len(raw)
            assert sha(rawpath)==evaluation['test']['predictions_sha256']
            runs.append(dict(seed=seed,run=run,correct=correct,n=len(raw),accuracy=100*correct/len(raw),
                invalid=invalid,train_seconds=train['train_seconds'],peak_allocated_gib=train['peak_allocated_gib'],
                peak_reserved_gib=train['peak_reserved_gib'],parameters=train['trainable_parameters'],
                steps=train['optimizer_steps'],tokens=train['training_tokens'],response_tokens=train['response_tokens']))
            predictions[(method,seed)]=raw
            for path in [trainpath,evalpath,rawpath]:inputs[str(path)]=sha(path)
        assert len({r['parameters'] for r in runs})==1
        rows.append(dict(method=method,runs=runs,accuracy_mean=mean(r['accuracy'] for r in runs),
            accuracy_sd=stdev(r['accuracy'] for r in runs),parameters=runs[0]['parameters'],
            time_mean_minutes=mean(r['train_seconds'] for r in runs)/60,
            memory_mean_gib=mean(r['peak_allocated_gib'] for r in runs)))
    for key in ('steps','tokens','response_tokens'):
        assert len({r[key] for row in rows for r in row['runs']})==1,key
    base=[]
    for method in ('BASE','BASE-Q'):
        run=f"{manifest['base_prefix'] if manifest else args.prefix}-{method}-s42-eval";path=Path('results/raw')/run/'test.json'
        metricpath=Path('results')/run/'metrics.json'
        raw=read(path);metrics=read(metricpath)
        check_meta(metrics,method,42,'evaluate')
        assert metrics['evaluated_checkpoint'] is None
        assert len(raw)==len(data['test'])
        for r,g in zip(raw,data['test']):assert r['id']==g['id'] and r['gold']==g['label'] and r['prediction']==parse_label(r['output'])
        correct=sum(r['prediction']==r['gold'] for r in raw)
        assert correct==metrics['test']['correct']
        assert metrics['test']['n']==len(raw) and metrics['test']['accuracy']==correct/len(raw)
        assert metrics['test']['invalid']==sum(r['prediction'] is None for r in raw)
        assert metrics['test']['predictions_sha256']==sha(path)
        base.append(dict(run=run,method=method,correct=correct,n=len(raw),accuracy=100*correct/len(raw),invalid=sum(r['prediction'] is None for r in raw)))
        inputs[str(path)]=sha(path)
        inputs[str(metricpath)]=sha(metricpath)
    out=Path('results/summary');out.mkdir(exist_ok=True)
    summary=dict(prefix=args.prefix,methods=rows,base=base,inputs_sha256=inputs,standard_deviation=f'sample, ddof=1; {len(seeds)} seeds',seeds=seeds,manifest=args.manifest)
    if manifest:
        summary['timing_by_batch']=[dict(method=row['method'],initial_mean_minutes=mean(r['train_seconds'] for r in row['runs'] if r['seed'] in (42,2026))/60,extension_minutes=next(r['train_seconds']/60 for r in row['runs'] if r['seed']==3407)) for row in rows]
        summary['inputs_sha256'][args.manifest]=sha(args.manifest)
        for path in {entry['config'] for entry in manifest['runs']}: summary['inputs_sha256'][path]=sha(path)
    (out/'summary.json').write_text(json.dumps(summary,indent=2)+'\n')
    table=[r'\begin{tabular}{l'+'r'*(len(seeds)+4)+'}',r'\toprule',
           'Method & Params (M) & '+' & '.join(f'Seed {s}' for s in seeds)+r' & Mean $\pm$ SD & GiB & Min \\',r'\midrule']
    for r in rows:
        scores=' & '.join(f"{x['accuracy']:.2f}" for x in r['runs'])
        table.append(f"{r['method']} & {r['parameters']/1e6:.3f} & {scores} & ${r['accuracy_mean']:.2f}\\pm{r['accuracy_sd']:.2f}$ & {r['memory_mean_gib']:.2f} & {r['time_mean_minutes']:.1f}"+r' \\')
    table.extend([r'\bottomrule',r'\end{tabular}'])
    Path('report/results-table.tex').write_text('\n'.join(table)+'\n')
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    plt.rcParams.update({'font.size':9,'axes.spines.top':False,'axes.spines.right':False,'pdf.fonttype':42})
    colors=['#245C91','#D47A24','#388567','#9065AC','#B8434F','#526775']
    fig,axes=plt.subplots(1,2,figsize=(7,2.6),layout='constrained')
    for r,c in zip(rows,colors):
        for ax,key,label in zip(axes,('memory_mean_gib','time_mean_minutes'),('Peak allocated memory (GiB)','Training time (minutes)')):
            ax.errorbar(r[key],r['accuracy_mean'],yerr=r['accuracy_sd'],fmt='o',color=c,capsize=3)
            offsets={'L-U':(-27,-5),'L-A':(8,-16),'L-M':(8,-30),'L-L':(8,18),'A-B':(8,3)} if key=='memory_mean_gib' else {'L-U':(-27,-7),'L-A':(-27,-25),'L-M':(8,-28),'L-L':(8,16),'A-B':(8,4)}
            ax.annotate(r['method'],(r[key],r['accuracy_mean']),xytext=offsets.get(r['method'],(6,5)),textcoords='offset points',fontsize=8,arrowprops=dict(arrowstyle='-',color=c,lw=.6,shrinkA=2,shrinkB=4))
            ax.set_xlabel(label);ax.set_ylabel('Test accuracy (%)');ax.grid(alpha=.15)
    for ax in axes: ax.margins(x=.25,y=.2)
    fig.savefig('report/figures/accuracy-cost.pdf');fig.savefig('report/figures/accuracy-cost.png',dpi=200);plt.close(fig)
    fig,axes=plt.subplots(2,3,figsize=(7,3.8),sharex=True,sharey=True,layout='constrained')
    for ax,row,c in zip(axes.flat,rows,colors):
        for run,style in zip(row['runs'],('-','--',':')):
            logs=[json.loads(line) for line in (Path('results')/run['run']/'train.jsonl').read_text().splitlines()]
            chunks=[logs[i:i+25] for i in range(0,len(logs),25)]
            ax.plot([x[-1]['step'] for x in chunks],[mean(y['loss'] for y in x) for x in chunks],style,color=c,label=str(run['seed']))
        ax.set_title(row['method']);ax.set_xlabel('Update');ax.set_ylabel('Response loss');ax.legend(fontsize=7);ax.grid(alpha=.15)
    fig.savefig('report/figures/learning-curves.pdf');plt.close(fig)
    with plt.rc_context({'font.size':16}):
        fig,ax=plt.subplots(figsize=(7.2,3.8),layout='constrained')
        for i,(row,c) in enumerate(zip(rows,colors)):
            ax.errorbar(i,row['accuracy_mean'],yerr=row['accuracy_sd'],fmt='D',color=c,capsize=5,markersize=7)
            ax.scatter([i+(j-(len(row['runs'])-1)/2)*.12 for j in range(len(row['runs']))],[r['accuracy'] for r in row['runs']],facecolors='none',edgecolors=c,s=45)
        ax.set_xticks(range(len(rows)),[r['method'] for r in rows]);ax.set_ylabel('Test accuracy (%)')
        ax.margins(y=.2);ax.grid(axis='y',alpha=.2)
        fig.savefig('report/figures/accuracy-seeds.pdf');fig.savefig('report/figures/accuracy-seeds.png',dpi=180);plt.close(fig)
    print(json.dumps(summary,indent=2))


if __name__=='__main__':main()
