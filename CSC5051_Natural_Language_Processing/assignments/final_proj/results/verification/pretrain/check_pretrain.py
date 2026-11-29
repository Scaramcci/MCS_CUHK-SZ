"""Independent CPU protocol checks; no GPU/production modification."""
import ast, hashlib, json, math, os, random, sys, tempfile, types, unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT/'src'))
from protocol import allocation, normalize_text, parse_label
SOURCE=ROOT/'src/run_experiment.py'
functions=[x for x in ast.parse(SOURCE.read_text()).body if isinstance(x,ast.FunctionDef) and x.name in ['digest','write_json','read_json','prepare','encode_rows']]
ns=dict(Path=Path,json=json,hashlib=hashlib,random=random,normalize_text=normalize_text)
exec(compile(ast.Module(body=functions,type_ignores=[]),str(SOURCE),'exec'),ns)
class Tokenizer:
    eos_token_id=0
    pad_token_id=0
    def encode(self,text,add_special_tokens=False):
        # Deliberately different response lengths to expose gold-dependent truncation.
        if text==' negative': return [301,302]
        if text==' positive': return [303]
        return [ord(c)+1 for c in text]
class Independent(unittest.TestCase):
    def test_mask_and_gold_independent_truncation(self):
        rows=[dict(id=i,text='a'*400,label=i) for i in [0,1]]
        encoded=ns['encode_rows'](rows,Tokenizer(),dict(max_length=96))
        self.assertEqual(encoded[0]['prompt'],encoded[1]['prompt'])
        for r in encoded:
            self.assertTrue(r['truncated'])
            self.assertEqual(len(r['input_ids']),96)
            self.assertEqual(len(r['labels']),96)
            self.assertEqual(len(r['attention_mask']),96)
            n=len(r['prompt']);end=r['real_tokens']
            self.assertEqual(r['labels'][:n],[-100]*n)
            self.assertEqual(r['labels'][n:end],r['input_ids'][n:end])
            self.assertEqual(r['labels'][end:],[-100]*(96-end))
            self.assertEqual(sum(x!=-100 for x in r['labels'][1:]),r['response_tokens'])
            self.assertEqual(r['labels'][end-1],0) # supervised EOS
            self.assertTrue(all(x==0 for x in r['attention_mask'][end:]))
            self.assertEqual(r['prompt'][-11:],Tokenizer().encode('\nSentiment:'))
    def test_frozen_split_dedup_balance_and_replay(self):
        ds={'validation':[dict(idx=0,sentence='Final Test',label=1)],
            'train':[dict(idx=i,sentence=f'unique sample {i}',label=i%2) for i in range(30)]}
        ds['train'] += [dict(idx=30,sentence=' FINAL   TEST ',label=1),dict(idx=31,sentence=' Unique sample 0 ',label=0)]
        stub=types.ModuleType('datasets');stub.load_dataset=lambda *a,**kw: ds
        sys.modules['datasets']=stub
        cfg=dict(dataset='synthetic-test-only',dataset_revision='stub',train_size=8,dev_size=4,split_seed=5051)
        old=Path.cwd();blobs=[]
        try:
            for _ in range(2):
                with tempfile.TemporaryDirectory(dir=Path(__file__).parent) as d:
                    os.chdir(d);ns['prepare'](cfg)
                    manifest=ns['read_json']('results/data-manifest.json')
                    self.assertEqual(manifest['excluded_training_rows'],2)
                    self.assertEqual(manifest['class_counts']['train'],[4,4])
                    self.assertEqual(manifest['class_counts']['dev'],[2,2])
                    self.assertEqual(manifest['data_sha256'],ns['digest']('data/frozen.json'))
                    data=ns['read_json']('data/frozen.json');keys=[{normalize_text(r['text']) for r in data[k]} for k in ['train','dev','test']]
                    self.assertFalse(keys[0]&keys[1] or keys[0]&keys[2] or keys[1]&keys[2])
                    blobs.append(Path('data/frozen.json').read_bytes())
                    with self.assertRaises(FileExistsError):ns['prepare'](cfg)
                    os.chdir(old)
            self.assertEqual(*blobs)
        finally:os.chdir(old)
    def test_accumulation_unequal_tokens_and_tail(self):
        counts=[2,3,5,2,4,1,3,2];losses=[.1,.3,.7,.8,.2,.6,.4,.5]
        total=sum(counts)
        full=sum(n*x for n,x in zip(counts,losses))/total
        accumulated=0
        for start in range(0,len(counts),3):
            n=sum(counts[start:start+3]);mean=sum(a*b for a,b in zip(counts[start:start+3],losses[start:start+3]))/n
            accumulated+=mean*n/total
        self.assertAlmostEqual(full,accumulated)
        groups=[min(16,5000-i) for i in range(0,5000,16)]
        self.assertEqual(groups[-1],8);self.assertEqual(sum(groups)*2,10000);self.assertEqual(len(groups)*2,626)
    def test_parameter_budget_and_adapter_rounding(self):
        target=9232384
        for method in ['L-U','L-A','L-M','L-L','Q-U']:
            a,m=allocation(method,28,9728,31488)
            self.assertEqual(sum(a)*9728+sum(m)*31488,target)
            self.assertGreaterEqual(min(a+m),1)
        h=1536;width=round((target/28-h)/(2*h+1))
        actual=28*(2*h*width+width+h)
        self.assertLess(abs(actual-target)/target,.01)
        self.assertEqual(width,107)
if __name__=='__main__':
    print(json.dumps({'source_sha256':hashlib.sha256(SOURCE.read_bytes()).hexdigest(),'scope':'AST-isolated pure Python; synthetic fixture only; no GPU tests'},indent=2),flush=True)
    unittest.main(verbosity=2)
