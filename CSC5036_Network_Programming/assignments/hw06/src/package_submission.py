"""Assemble the exact teacher-required files, excluding keys and caches."""
from pathlib import Path
import hashlib,json,zipfile,shutil
root=Path(__file__).resolve().parents[1]
work=root/'src/Assignment-6'
files=[]
for directory in ['collective','network','benchmark','tests','config']:
 files.extend(sorted((work/directory).glob('*.py')))
files.extend([work/'requirements.txt',work/'report.md'])
files.extend(sorted((work/'raw_data').glob('*.csv')))
files.extend(work/'plots'/n for n in ['pingpong_fitting.png','broadcast_comparison_N4.png','broadcast_comparison_N8.png','allreduce_theory_N4.png','allreduce_theory_N8.png'])
assert len(list((work/'raw_data').glob('*.csv')))==3
assert not __import__('re').search(r'\bpending\b', (work/'report.md').read_text().lower())
out=root/'submission';out.mkdir(exist_ok=True)
folder=out/'226040255_hw6';folder.mkdir(exist_ok=True)
manifest={}
for p in files:
 rel=p.relative_to(work);target=folder/rel;target.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(p,target)
 manifest[str(rel)]=hashlib.sha256(p.read_bytes()).hexdigest()
with zipfile.ZipFile(out/'226040255_hw6.zip','w',zipfile.ZIP_DEFLATED) as z:
 for rel in manifest:z.write(folder/rel,rel)
(root/'results/submission-manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
print(out/'226040255_hw6.zip')
