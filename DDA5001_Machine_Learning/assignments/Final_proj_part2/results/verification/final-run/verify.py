"""Independent final run, official export, and paired-analysis checks."""
from pathlib import Path
import hashlib
import importlib.util
import json
import subprocess
import sys
import zipfile

ROOT=Path(__file__).resolve().parents[3]
OUT=Path(__file__).resolve().parent
RUN=ROOT/'local_artifacts/run-20261205'
SRC=ROOT/'src'
def sha(path):
    with path.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def load(path):return json.loads(path.read_text())
hashes={}
for line in (RUN/'setup/output-sha256.txt').read_text().splitlines():
    expected,name=line.split(maxsplit=1)
    hashes[name]=sha(RUN/name)
    assert hashes[name]==expected,name
assert len(hashes)==62
assert sha(RUN/'booking-run/scores/opd-ifeval.jsonl')=='da16808781a5116f81b4ad0a5ca5bf1577c369d58dfe87b199076b42d1af37c6'
assert (RUN/'setup/pipeline.exit').read_text().strip()=='0'
timing=[line.split() for line in (RUN/'booking-run/timing.tsv').read_text().splitlines()]
assert [r[0] for r in timing]==['start','sft_trained','opd_trained','sft_math_scored',
    'sft_ifeval_scored','opd_math_scored','opd_ifeval_scored','report_ready']
stamps=[int(r[1]) for r in timing]
assert stamps==sorted(stamps)
assert stamps[-1]-stamps[0]==int((RUN/'booking-run/elapsed-seconds.txt').read_text())==12711
assert 'Report ready after 12711 seconds' in (RUN/'setup/pipeline.txt').read_text()
for arm in ('original','teacher'):
    for benchmark in ('math','ifeval'):
        assert (RUN/f'booking-run/scores/{arm}-{benchmark}.jsonl').read_bytes()==(SRC/f'data/reference/{arm}-{benchmark}.jsonl').read_bytes()
assert (RUN/'booking-run/data/math-panel.jsonl').read_bytes()==(SRC/'data/math-panel.jsonl').read_bytes()

replay=load(ROOT/'results/verification/full-score-replay/verification.json')
expected_mismatches=load(ROOT/'results/verification/provided-reference-replay-isolated/verification.json')['mismatches']
assert replay['mismatches']==expected_mismatches
assert len(replay['replay'])==8
assert all(r['mismatches']==0 for name,r in replay['replay'].items() if name.startswith(('sft-','opd-')))
independent=load(ROOT/'results/verification/full-score-replay/independent-analysis.json')
remote=load(RUN/'analysis.json')
assert independent==remote
assert independent['ifeval_transitions']=={
 'sft':{'retained':407,'lost':13,'gained':11,'still_failing':110},
 'opd':{'retained':400,'lost':20,'gained':16,'still_failing':105}}
command=[sys.executable,'-B',str(SRC/'analyze_results.py'),str(RUN/'booking-run/scores')]
completed=subprocess.run(command,text=True,capture_output=True)
(OUT/'official-analyze.stdout.json').write_text(completed.stdout)
(OUT/'official-analyze.stderr.txt').write_text(completed.stderr)
assert completed.returncode==0 and json.loads(completed.stdout)==independent
check=subprocess.run([sys.executable,'-B',str(SRC/'check_analysis.py')],text=True,capture_output=True)
(OUT/'official-check.txt').write_text(check.stdout+check.stderr)
assert check.returncode==0

spec=importlib.util.spec_from_file_location('official_export',SRC/'export_analysis.py')
module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
expected_names={'README.md',*module.CODE,*(f'booking-run/{name}' for name in module.RUN_FILES)}
archive=RUN/'part2-analysis.zip'
zip_hashes={}
with zipfile.ZipFile(archive) as z:
    assert z.testzip() is None
    assert len(z.namelist())==len(set(z.namelist()))
    assert set(z.namelist())==expected_names
    assert z.read('README.md').decode()==module.INSTRUCTIONS
    for name in z.namelist():
        assert not name.startswith('/') and '..' not in Path(name).parts
        assert not name.endswith(('.safetensors','.bin','.pt','.pth','.ckpt'))
        content=z.read(name)
        if name!='README.md':
            path=RUN/name if name.startswith('booking-run/') else SRC/name
            assert content==path.read_bytes(),name
        zip_hashes[name]=hashlib.sha256(content).hexdigest()
summary={'executor':'/root/verify_p2','status':'PASS_WITH_KNOWN_REFERENCE_LABEL_DISCREPANCY',
         'remote_output_files_verified':len(hashes),'pipeline_exit':0,'elapsed_seconds':12711,
         'new_adapter_response_replays':8328,'new_adapter_label_mismatches':0,
         'all_response_replays':16656,'provided_teacher_known_label_mismatches':4,
         'analysis_matches_independent_and_official':True,'ifeval_transitions':independent['ifeval_transitions'],
         'official_export_files':len(zip_hashes),'official_export_sha256':sha(archive),
         'output_sha256':hashes,'zip_members_sha256':zip_hashes,
         'scope':'Technical run and official machine export; report/candidate package reserved for Reviewer'}
(OUT/'verification.json').write_text(json.dumps(summary,indent=2)+'\n')
print(json.dumps({k:v for k,v in summary.items() if k not in ('output_sha256','zip_members_sha256')},indent=2))
