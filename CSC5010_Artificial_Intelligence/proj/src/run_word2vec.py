"""Run teacher-referenced Word2Vec; CBOW/Skip-Gram unchanged, SGNS fixes documented."""
import argparse, hashlib, json, os, platform, random, runpy, sys, time
from pathlib import Path
import numpy as np
import torch
ROOT = Path(__file__).resolve().parents[1]

def main():
    p=argparse.ArgumentParser();p.add_argument('model',choices=['cbow','skipgram','sgns']);p.add_argument('--run-id',required=True);a=p.parse_args()
    out=ROOT/'results'/a.run_id;out.mkdir(parents=True,exist_ok=False)
    weights=ROOT/'checkpoints'/a.run_id;weights.mkdir(parents=True,exist_ok=False)
    os.environ['NLTK_DATA']=str(ROOT/'data/nltk')
    import nltk
    nltk.data.path.insert(0,os.environ['NLTK_DATA'])
    random.seed(42);np.random.seed(42);torch.manual_seed(42);torch.cuda.manual_seed_all(42)
    torch.set_num_threads(4);torch.backends.cudnn.deterministic=True;torch.backends.cudnn.benchmark=False
    sources=ROOT/'src/word2vec'
    info={'model':a.model,'seed':42,'python':sys.version,'torch':torch.__version__,'nltk':nltk.__version__,'numpy':np.__version__,'platform':platform.platform(),'device':torch.cuda.get_device_name(0) if torch.cuda.is_available() else 'cpu','command':sys.argv,'started':time.time(),'files':{str(f.relative_to(ROOT)):hashlib.sha256(f.read_bytes()).hexdigest() for f in sources.glob('*.py')},'dataset_sha256':hashlib.sha256((ROOT/'data/nltk/corpora/reuters.zip').read_bytes()).hexdigest(),'epochs':10,'dimension':64,'batch_size':1024}
    (out/'run.json').write_text(json.dumps(info,indent=2))
    print(json.dumps(info,indent=2),flush=True)
    sys.path.insert(0,str(sources));os.chdir(weights)
    try:
        runpy.run_path(str(sources/(a.model+'.py')),run_name='__main__')
        info['status']='completed';info['exit_code']=0
    except BaseException:
        info['status']='failed';info['exit_code']=1;raise
    finally:
        info['finished']=time.time();(out/'run.json').write_text(json.dumps(info,indent=2))
if __name__=='__main__':main()
