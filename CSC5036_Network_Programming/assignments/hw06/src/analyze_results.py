"""Compute report statistics from the unedited teacher CSVs."""
import argparse
import csv
import hashlib
import importlib.util
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT / 'src/Assignment-6'


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('pingpong', type=Path)
    ap.add_argument('benchmarks', nargs=2, type=Path)
    ap.add_argument('--output', type=Path, required=True)
    args = ap.parse_args()
    spec = importlib.util.spec_from_file_location('fit', WORK/'benchmark/fit_pingpong.py')
    fit = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(fit)
    _, _, alpha_us, beta_ns, _, _ = fit.fit_alpha_beta(fit.load_rows([str(args.pingpong)]))
    result = {'alpha_us':alpha_us,'beta_ns_per_byte':beta_ns,'input_sha256':{
        p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in [args.pingpong,*args.benchmarks]},'world_sizes':{}}
    for path in args.benchmarks:
        rows=list(csv.DictReader(path.open()))
        worlds={int(r['world_size']) for r in rows}
        assert len(worlds)==1
        n=worlds.pop(); levels=math.ceil(math.log2(n)); a=alpha_us*1e-6; b=beta_ns*1e-9
        assert n in (4,8)
        assert len({r['run_uuid'] for r in rows})==1
        algos={}
        for r in rows:
            r['size_bytes']=int(r['size_bytes']);r['measured_s']=float(r['min_s'])
            assert r['measured_s']>0
            size=r['size_bytes'];algo=r['algorithm']
            if algo=='naive_broadcast':pred=(n-1)*(a+size*b)
            elif algo=='tree_broadcast':pred=levels*(a+size*b)
            elif algo=='tree_allreduce':pred=2*levels*(a+size*b)
            elif algo=='ring_allreduce':pred=2*(n-1)*(a+size/n*b)
            else:raise ValueError(algo)
            algos.setdefault(algo,[]).append({'bytes':size,'measured_s':r['measured_s'],'predicted_s':pred,'deviation_pct':100*(r['measured_s']-pred)/pred})
        assert len(rows)==44 and all(len(v)==11 for v in algos.values())
        for points in algos.values():points.sort(key=lambda x:x['bytes'])
        ratios=[]
        for x,y in zip(algos['tree_broadcast'],algos['naive_broadcast']):
            assert x['bytes']==y['bytes']
            ratios.append({'bytes':x['bytes'],'tree_over_naive':x['measured_s']/y['measured_s']})
        crossings=[]
        points=list(zip(algos['tree_allreduce'],algos['ring_allreduce']))
        for (t1,r1),(t2,r2) in zip(points,points[1:]):
            if (t1['measured_s']-r1['measured_s'])*(t2['measured_s']-r2['measured_s'])<0:
                crossings.append([t1['bytes'],t2['bytes']])
        result['world_sizes'][n]={'algorithms':algos,'broadcast_ratios':ratios,'broadcast_theory_ratio':levels/(n-1),'allreduce_crossing_intervals_bytes':crossings,'theory_crossover_bytes':((n-1)-levels)*a/(b*(levels-(n-1)/n)),'large_message_ring_over_tree_limit':(n-1)/(n*levels)}
    args.output.parent.mkdir(parents=True,exist_ok=True)
    args.output.write_text(json.dumps(result,indent=2))
    print(f'alpha_us={alpha_us:.12g}; beta_ns={beta_ns:.12g}')
    print(args.output)

if __name__=='__main__': main()
