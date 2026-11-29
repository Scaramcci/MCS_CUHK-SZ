"""Assemble explicit submission candidates; refuse to overwrite an existing package."""
from pathlib import Path
import shutil,hashlib,json,re,zipfile
ROOT=Path(__file__).resolve().parents[1]
IDENTITY=json.loads((ROOT/'local_artifacts/submission_identity.json').read_text())
NAMES={1:'Project1_CBOW',2:'Project2_SkipGram',3:'Project3_Transformer',4:'Project4_BERT'}
RUNS={1:['cbow-20261129'],2:['skipgram-20261129','sgns-20261129'],3:['transformer-A-20261129','transformer-B-20261129'],4:['bert-mrpc-mirror-20261129','bert-sst2-20261129']}
def copy(src,dest):
 dest.parent.mkdir(parents=True,exist_ok=True)
 if src.name.endswith('-console.txt'):
  dest.write_text(re.sub(r'/home/[^/\s]+','[HOME]',src.read_text()))
 else:shutil.copy2(src,dest)
def main():
 for number,name in NAMES.items():
  target=ROOT/'submission'/name
  if target.exists():raise FileExistsError(target)
  target.mkdir(parents=True)
  for suffix in ['pdf','html']:copy(ROOT/f'report/Project{number}_Report.{suffix}',target/f'report/Project{number}_Report.{suffix}')
  source=(ROOT/f'report/Project{number}_Report.html').read_text()
  for asset in re.findall(r'src="assets/([^"]+)"',source):copy(ROOT/'report/assets'/asset,target/'report/assets'/asset)
  copy(ROOT/'requirements-runtime.txt',target/'requirements-runtime.txt')
  for file in ['input-manifest.json','environment-base.json','environment-bert.json']:
   copy(ROOT/'results'/file,target/'evidence'/file)
  for run in RUNS[number]:
   for f in (ROOT/'results'/run).glob('*.json'):
    if f.name in ['evaluation.json','evaluation-personalized.json']:
     if f.name=='evaluation-personalized.json':copy(f,target/'results'/run/'evaluation.json')
    else:copy(f,target/'results'/run/f.name)
   copy(ROOT/'results'/(run+'-console.txt'),target/'results'/(run+'-console.txt'))
   if (ROOT/'results'/run/'evaluation-personalized-console.txt').exists():copy(ROOT/'results'/run/'evaluation-personalized-console.txt',target/'results'/run/'evaluation-console.txt')
  if number in [1,2]:
   models=['cbow'] if number==1 else ['skipgram','sgns']
   for f in ['run_word2vec.py','evaluate_word2vec.py']:copy(ROOT/'src'/f,target/'src'/f)
   for f in ['utils.py','vocab.py','LICENSE']+[m+'.py' for m in models]:copy(ROOT/'src/word2vec'/f,target/'src/word2vec'/f)
   for f in ['evaluateCD.py','simlex-999.txt','analogical reasoning task.txt']:copy(ROOT/'data/originals/Project1or2'/f,target/'data/originals/Project1or2'/f)
   # Corpus is downloadable; vectors are the generated outputs needed for evaluation.
   for m in models:
    run=m+'-20261129';copy(ROOT/f'checkpoints/{run}/{m}.vec',target/f'checkpoints/{run}/{m}.vec')
    for f in (ROOT/'data/evaluations'/run).glob('*.json'):copy(f,target/'data/evaluations'/run/f.name)
   # Cross-model summary supports the required paired report without adding unrelated models.
   for m in ['cbow','skipgram','sgns']:copy(ROOT/f'results/{m}-20261129/evaluation-personalized.json',target/f'evidence/{m}-evaluation.json')
   commands='\n'.join(f"python src/evaluate_word2vec.py {m} --run-id {m}-20261129 --student-id {IDENTITY['student_id']}" for m in models)
   training='\n'.join(f'python src/run_word2vec.py {m} --run-id {m}-new' for m in models)
   detail='Reuters corpus is downloaded with NLTK. Teacher evaluation inputs and generated embedding files are included. The required query realm is OOV; all other 49 queries have ten neighbors. The four displayed queries are selected using the supplied student ID as the random seed: take, saturday, win and man. SimLex and analogy display samples retain seed 42; the training results are unchanged.'
  elif number==3:
   for f in ['run_transformer.py','teacher_transformer.py']:copy(ROOT/'src'/f,target/'src'/f)
   for f in (ROOT/'data/THUCNews/data').glob('*.txt'):copy(f,target/'data/THUCNews/data'/f.name)
   (target/'requirements').mkdir(exist_ok=True)
   with zipfile.ZipFile(ROOT/'requirements/TransformerALL.zip') as original:
    with zipfile.ZipFile(target/'requirements/TransformerALL.zip','w',compression=zipfile.ZIP_DEFLATED) as minimal:
     minimal.writestr('run.py',original.read('run.py'))
   for run in RUNS[number]:
    for f in (ROOT/'data/predictions'/run).iterdir():copy(f,target/'data/predictions'/run/f.name)
   for task in ['A','B']:copy(ROOT/f'data/predictions/transformer-{task}-20261129/task{task}.misclassified',target/f'task{task}.misclassified')
   commands='python src/run_transformer.py --task A --run-id transformer-A-new\npython src/run_transformer.py --task B --run-id transformer-B-new';training=commands
   detail='The four teacher dataset text files are included unchanged. requirements/TransformerALL.zip is a minimal derivative containing only the original run.py (byte-identical), which the runner parses to retrieve the five practical examples. All original cached bytecode and unrelated archive entries are omitted from this submission; the full original archive remains preserved locally. The runner removes cross-split duplicates identically for A/B and retains 2500 test records. Final training weights are saved locally by the runner, but not included here because the teacher does not require a weight upload. Full predictions and both required misclassified files are included.'
  else:
   copy(ROOT/'src/run_bert.py',target/'src/run_bert.py')
   for run in RUNS[number]:copy(ROOT/'data/predictions'/run/'predictions.json',target/'data/predictions'/run/'predictions.json')
   commands='python src/run_bert.py mrpc --run-id bert-mrpc-new\npython src/run_bert.py sst2 --run-id bert-sst2-new';training=commands
   detail='Public pretrained weights and GLUE datasets are downloaded by the runner. If direct connectivity is unavailable, set HF_ENDPOINT=https://hf-mirror.com. Both final models were saved locally and independently reloaded; weights are not included because the teacher does not require uploading them. All reported scores are validation metrics. The five practical cases per task are the teacher-selected training examples.'
  readme=f'''# {name}

Name: {IDENTITY['name']}
Student ID: {IDENTITY['student_id']}

Open report/Project{number}_Report.pdf. The editable HTML and its image assets are included. Results and screenshots come from actual local experiments, not teacher examples. {detail}

## Environment and commands

Python 3.10. Run from this extracted directory. Install PyTorch suitable for your hardware, then the remaining pinned packages in requirements-runtime.txt. Recorded original and BERT environments are in evidence/. GPU use was local; no paid cloud service was used. The run ID must be new for a training rerun, because existing training directories are never overwritten.

```bash
python -m pip install -r requirements-runtime.txt
'''
  if number in [1,2]:readme+='python -c "import nltk; [nltk.download(x, download_dir=\'data/nltk\') for x in [\'reuters\',\'punkt\',\'punkt_tab\']]"\n'
  readme+=commands+'\n```\n'
  if number in [1,2]:readme+='\nTo retrain:\n```bash\n'+training+'\n```\n'
  readme+='''
## Evidence and provenance

results/ contains exact commands, source hashes, actual completion statuses and complete stdout with local home paths redacted. evidence/ includes input hashes and dependency versions. SHA256SUMS.json covers every other packaged file. Images labeled saved stdout are actual Chromium screenshots of the saved output viewer with overwritten progress updates collapsed. Training and evaluation code is supplied; report HTML is editable without rerunning experiments.

The reports cite the teacher-provided requirements and upstream source/model resources. Original code licenses are preserved where applicable. The author information and student-ID-based KNN selection are complete. No files have been uploaded to the school.
'''
  (target/'README.md').write_text(readme)
  manifest={str(f.relative_to(target)):hashlib.sha256(f.read_bytes()).hexdigest() for f in sorted(target.rglob('*')) if f.is_file()}
  (target/'SHA256SUMS.json').write_text(json.dumps(manifest,indent=2))
  archive=target.with_suffix('.zip')
  with zipfile.ZipFile(archive,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as z:
   for f in sorted(target.rglob('*')):
    if f.is_file():z.write(f,f.relative_to(target.parent))
  with zipfile.ZipFile(archive) as z:assert z.testzip() is None
  print(name,archive.stat().st_size,hashlib.sha256(archive.read_bytes()).hexdigest())
if __name__=='__main__':main()
