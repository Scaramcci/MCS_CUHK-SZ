"""Independent entry-point, frozen-data and queue checks, without GPU jobs."""
import argparse, ast, contextlib, hashlib, io, json, os, random, sys, tempfile, types, unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT/'src'))
from protocol import normalize_text
source=ROOT/'src/run_experiment.py';tree=ast.parse(source.read_text())
class Checks(unittest.TestCase):
    def test_actual_frozen_data(self):
        raw=(ROOT/'data/frozen.json').read_bytes();data=json.loads(raw);m=json.loads((ROOT/'results/data-manifest.json').read_text())
        self.assertEqual(hashlib.sha256(raw).hexdigest(),m['data_sha256'])
        self.assertEqual({k:len(v) for k,v in data.items()},{'train':5000,'dev':1000,'test':872})
        keys={k:{normalize_text(r['text']) for r in v} for k,v in data.items()}
        for a,b in [('train','dev'),('train','test'),('dev','test')]:self.assertFalse(keys[a]&keys[b])
        for k,rows in data.items():
            self.assertEqual([r['id'] for r in rows],m['split_ids'][k])
            self.assertEqual([sum(r['label']==i for r in rows) for i in [0,1]],m['class_counts'][k])
            self.assertTrue(all(r['label'] in [0,1] for r in rows))
        self.assertEqual(m['class_counts']['train'],[2500,2500]);self.assertEqual(m['class_counts']['dev'],[500,500])
        self.assertEqual(len(keys['train']),5000);self.assertEqual(len(keys['dev']),1000)
    def test_entry_guards_before_run(self):
        called=[];ns=dict(argparse=argparse,Path=Path,read_json=lambda p:{},run=lambda *a:called.append(a),prepare=lambda *a:None)
        exec(compile(ast.Module(body=[x for x in tree.body if isinstance(x,ast.FunctionDef) and x.name=='main'],type_ignores=[]),str(source),'exec'),ns)
        old=sys.argv
        try:
            cases=[['evaluate'],['train','--method','BASE'],['smoke','--checkpoint',str(ROOT)],['evaluate','--method','BASE','--checkpoint',str(ROOT)],['evaluate','--checkpoint','/nonexistent/b9']]
            for args in cases:
                with self.subTest(args=args),contextlib.redirect_stderr(io.StringIO()):
                    sys.argv=['run_experiment.py',*args,'--run-id','guard-check']
                    with self.assertRaises(SystemExit) as error:ns['main']()
                    self.assertEqual(error.exception.code,2);self.assertFalse(called)
            sys.argv=['run_experiment.py','evaluate','--checkpoint',str(ROOT),'--run-id','guard-check'];ns['main']();self.assertEqual(len(called),1)
        finally:sys.argv=old
    def test_provenance_selected_config(self):
        f=next(x for x in tree.body if isinstance(x,ast.FunctionDef) and x.name=='provenance')
        assignment=next(k for k in f.body[0].value.keywords if k.arg=='config_sha256')
        self.assertIsInstance(assignment.value.args[0],ast.Name)
        self.assertEqual(assignment.value.args[0].id,'config_path')
        run=next(x for x in tree.body if isinstance(x,ast.FunctionDef) and x.name=='run')
        call=next(x for x in ast.walk(run) if isinstance(x,ast.Call) and isinstance(x.func,ast.Name) and x.func.id=='provenance')
        self.assertEqual(ast.unparse(call.args[1]),'args.config')
    def test_queue_order_and_failfast(self):
        queue_source=ROOT/'src/run_queue.py';ns={'__name__':'isolated_verification'};exec(compile(queue_source.read_text(),str(queue_source),'exec'),ns)
        oldargv=sys.argv;oldcwd=Path.cwd();calls=[]
        class Monitor:
            def terminate(self):pass
            def wait(self,timeout):return 0
        fake=types.SimpleNamespace(Popen=lambda *a,**k:Monitor(),STDOUT=-2)
        cfg=json.loads((ROOT/'configs/experiment.json').read_text())
        try:
            with tempfile.TemporaryDirectory(dir=Path(__file__).parent) as d:
                os.chdir(d);Path('config.json').write_text(json.dumps(cfg))
                fake.run=lambda cmd,**kw:(calls.append(cmd) or types.SimpleNamespace(returncode=0))
                ns['subprocess']=fake;sys.argv=['run_queue.py','--prefix','pass','--config','config.json']
                with contextlib.redirect_stdout(io.StringIO()):ns['main']()
                self.assertEqual(len(calls),26);self.assertTrue(all(c[2]=='train' for c in calls[:12]));self.assertTrue(all(c[2]=='evaluate' for c in calls[12:]))
                self.assertEqual(len({(c[c.index('--method')+1],c[c.index('--seed')+1]) for c in calls[:12]}),12)
                self.assertTrue(all('--checkpoint' in c for c in calls[12:24]));self.assertTrue(all('--checkpoint' not in c for c in calls[24:]))
                calls.clear();fake.run=lambda cmd,**kw:(calls.append(cmd) or types.SimpleNamespace(returncode=7))
                sys.argv=['run_queue.py','--prefix','fail','--config','config.json']
                with contextlib.redirect_stdout(io.StringIO()),self.assertRaises(SystemExit):ns['main']()
                self.assertEqual(len(calls),1)
        finally:sys.argv=oldargv;os.chdir(oldcwd)
if __name__=='__main__':
    print(json.dumps({p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in [source,ROOT/'src/run_queue.py',ROOT/'data/frozen.json']},indent=2),flush=True)
    unittest.main(verbosity=2)
