"""Independent evidence/calculation verification, without importing author analysis."""
from pathlib import Path
import json,csv,math,hashlib,zipfile,uuid,subprocess,os,sys,datetime
OUT=Path(__file__).resolve().parent
ROOT=OUT.parents[2];WORK=ROOT/'src/Assignment-6';E=ROOT/'results/connection-20261206'
summary={'executor':'/root/verifier','date_utc':datetime.datetime.now(datetime.timezone.utc).isoformat()}
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
old=json.loads((ROOT/'results/verification/local-v1/summary.json').read_text())['source_sha256']
assert all(sha(WORK/f)==h for f,h in old.items())
summary['collective_and_test_hashes_unchanged']=True
with zipfile.ZipFile(ROOT/'Assignment-6.zip') as z:
 preserved={name:sha(WORK/name)==hashlib.sha256(z.read('Assignment-6/'+name)).hexdigest() for name in ['network/comm.py','network/launcher.py','tests/test_correctness.py','benchmark/ping_pong.py','benchmark/run_benchmark.py','benchmark/fit_pingpong.py','benchmark/plot.py']}
 assert all(preserved.values());summary['teacher_preserved']=preserved
for rank in range(8):
 lines=(E/'20261206T110406Z-upload'/f'rank{rank}.stdout').read_text().splitlines()
 assert len(lines)==13
 for line in lines:
  h,name=line.split(maxsplit=1);assert sha(WORK/name)==h
 assert json.loads((E/'20261206T110406Z-upload'/f'rank{rank}.json').read_text())['exit_code']==0
summary['uploaded_source_matches_all_eight_ranks']=True
hosts=json.loads((E/'inventory-working.json').read_text())
assert len(hosts)==8 and len({h['instance_id'] for h in hosts})==8 and len({h['private'] for h in hosts})==8
assert {h['type'] for h in hosts}=={'t3.small'} and {h['az'] for h in hosts}=={'us-east-1a'}
summary['inventory']={'distinct_instances':8,'distinct_private_ips':8,'instance_type':'t3.small','az':'us-east-1a','python':sorted({h['python'] for h in hosts})}
raw=WORK/'raw_data';pf=raw/'pingpong_20261206T110449Z.csv';pr=list(csv.DictReader(pf.open()))
assert [int(r['size_bytes']) for r in pr]==[1,64,1024,16384,262144,1048576,4194304,16777216]
assert pf.read_bytes()==(E/'20261206T110449Z-pingpong/rank1.stdout').read_bytes()
assert json.loads((E/'20261206T110449Z-pingpong/rank1.json').read_text())['exit_code']==0
for r in pr:
 n=int(r['size_bytes']);assert int(r['rounds'])==(100 if n<=65536 else (30 if n<=1048576 else 10))
 assert 0<float(r['min_us'])<=float(r['median_us']) and float(r['min_us'])<=float(r['mean_us'])
 assert float(r['stdev_us'])>=0
c=min(float(r['min_us']) for r in pr if int(r['size_bytes'])==1)
m=sum(int(r['size_bytes'])*(float(r['min_us'])-c) for r in pr)/sum(int(r['size_bytes'])**2 for r in pr)
a=c/2;b=m*500
A=json.loads((ROOT/'results/analysis.json').read_text())
close=lambda x,y:math.isclose(x,y,rel_tol=1e-12,abs_tol=1e-12)
assert close(a,A['alpha_us']) and close(b,A['beta_ns_per_byte'])
summary.update(alpha_us=a,beta_ns_per_byte=b,pingpong_rows=8,pingpong_client_exit_code=0,pingpong_server_exit_code=1)
summary['pingpong_note']='Server logged completed measurement client before accepting a second connection from rank7; second connection closed mid-header. Client CSV is complete and byte-identical to retrieved stdout. Exact origin of second connection not proven.'
summary['benchmark_checks']={};inputs=[pf];ids=[]
expected_sizes=[64,256,1024,4096,16384,65536,262144,1048576,4194304,16777216,67108864]
for N,filename,run in [(4,'benchmark_N4_2026-12-06T110529Z.csv','20261206T110527Z-benchmark4'),(8,'benchmark_N8_2026-12-06T110654Z.csv','20261206T110652Z-benchmark8')]:
 f=raw/filename;inputs.append(f);rows=list(csv.DictReader(f.open()));assert len(rows)==44
 ids.append(next(iter({r['run_uuid'] for r in rows})));uuid.UUID(ids[-1]);assert len({r['run_uuid'] for r in rows})==1
 assert {r['instance_id'] for r in rows}=={hosts[0]['instance_id']}
 assert {r['instance_type'] for r in rows}=={'t3.small'} and {r['az'] for r in rows}=={'us-east-1a'}
 assert {int(r['world_size']) for r in rows}=={N}
 assert len({r['timestamp_utc'] for r in rows})==1
 assert all(r['student_id'] and r['student_name'] for r in rows)
 assert len({(r['algorithm'],r['size_bytes']) for r in rows})==44
 algorithms=['naive_broadcast','tree_broadcast','tree_allreduce','ring_allreduce'];L=int(math.log2(N));entry=A['world_sizes'][str(N)]
 table={}
 for algo in algorithms:
  sub=sorted([r for r in rows if r['algorithm']==algo],key=lambda r:int(r['size_bytes']))
  assert [int(r['size_bytes']) for r in sub]==expected_sizes
  for r,point in zip(sub,entry['algorithms'][algo]):
   n=int(r['size_bytes']);t=float(r['min_s']);median=float(r['median_s']);mean=float(r['mean_s'])
   assert 0<t<=median and t<=mean
   assert int(r['rounds'])==(20 if n<=262144 else 5)
   assert r['operation']==('broadcast' if 'broadcast' in algo else 'allreduce')
   alpha=a/1e6;beta=b/1e9
   pred={'naive_broadcast':(N-1)*(alpha+n*beta),'tree_broadcast':L*(alpha+n*beta),'tree_allreduce':2*L*(alpha+n*beta),'ring_allreduce':2*(N-1)*alpha+2*(N-1)/N*n*beta}[algo]
   assert point['bytes']==n and close(point['measured_s'],t) and close(point['predicted_s'],pred)
   assert close(point['deviation_pct'],100*(t/pred-1))
   table[(algo,n)]=t
 for point in entry['broadcast_ratios']:
  n=point['bytes'];assert close(point['tree_over_naive'],table['tree_broadcast',n]/table['naive_broadcast',n])
 cross=[]
 for x,y in zip(expected_sizes,expected_sizes[1:]):
  if (table['tree_allreduce',x]-table['ring_allreduce',x])*(table['tree_allreduce',y]-table['ring_allreduce',y])<0:cross.append([x,y])
 assert cross==entry['allreduce_crossing_intervals_bytes']
 pred_cross=(N-1-L)*(a/1e6)/((b/1e9)*(L-(N-1)/N))
 assert close(pred_cross,entry['theory_crossover_bytes'])
 assert close(entry['broadcast_theory_ratio'],L/(N-1))
 assert close(entry['large_message_ring_over_tree_limit'],(N-1)/(N*L))
 for rank in range(N):
  assert json.loads((E/run/f'rank{rank}.json').read_text())['exit_code']==0
  assert not (E/run/f'rank{rank}.stderr').read_text()
 assert ids[-1] in (E/run/'rank0.stdout').read_text() and filename in (E/run/'rank0.stdout').read_text()
 summary['benchmark_checks'][str(N)]={'rows':44,'sizes_per_algorithm':11,'all_rank_exit_codes':0,'theory_crossover_bytes':pred_cross,'measured_crossover_interval_bytes':cross,'all_analysis_values_match':True}
assert ids[0]!=ids[1]
assert all(A['input_sha256'][p.name]==sha(p) for p in inputs)
summary['input_sha256']={p.name:sha(p) for p in inputs}
env=os.environ.copy();env.pop('PYTHONPATH',None);env['MPLCONFIGDIR']=str(OUT/'mpl-cache')
commands=[[sys.executable,str(WORK/'benchmark/fit_pingpong.py'),str(pf),'--output',str(OUT/'plots/pingpong_fitting.png')],[sys.executable,str(WORK/'benchmark/plot.py'),*[str(p) for p in inputs[1:]],'--alpha-us',str(a),'--beta-ns',str(b),'--output-dir',str(OUT/'plots')]]
summary['plot_commands']=[]
for i,cmd in enumerate(commands):
 r=subprocess.run(cmd,env=env,capture_output=True,text=True);(OUT/f'plot-{i}.txt').write_text(r.stdout+r.stderr);assert r.returncode==0
 summary['plot_commands'].append({'command':cmd,'exit_code':r.returncode})
summary['plot_hash_equal']={f.name:sha(f)==sha(WORK/'plots'/f.name) for f in (OUT/'plots').glob('*.png')}
summary['passed']=True
(OUT/'summary.json').write_text(json.dumps(summary,indent=2));print(json.dumps(summary,indent=2))
