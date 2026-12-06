"""Independent coverage/aggregation and fixed-grader replay of recorded responses.

Use --arms original teacher for supplied reference scores; all four arms for a
completed run. No GPU/model loading. Output directory must be new.
"""
import argparse
import ast
from collections import Counter
import csv
from fractions import Fraction
import hashlib
import importlib.metadata
import json
import math
from pathlib import Path
import random
import sys
import time

ROOT = Path(__file__).resolve().parents[2]
sys.dont_write_bytecode = True

def sha(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()

def read(path):
    return [json.loads(line) for line in path.read_text().splitlines() if line.strip()]

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--scores', type=Path, required=True)
    parser.add_argument('--out', type=Path, required=True)
    parser.add_argument('--arms', nargs='+', default=['original','teacher','sft','opd'])
    parser.add_argument('--benchmarks', nargs='+', choices=['math','ifeval'], default=['math','ifeval'])
    parser.add_argument('--skip-regrade', action='store_true')
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=False)
    start = time.monotonic()
    assets = ROOT/'src/assets'
    pins = ['math-verify','nltk','langdetect','absl-py','immutabledict',
            'latex2sympy2-extended','sympy','regex']
    if not args.skip_regrade:
        import nltk
        import langdetect
        nltk.data.path.insert(0,str(assets/'nltk'))
        langdetect.DetectorFactory.seed = 0
        sys.path.insert(0,str(assets))
        from instruction_following_eval import evaluation_lib as grader
        # Execute only the unmodified course math_score function, avoiding GPU imports.
        tree = ast.parse((ROOT/'src/evaluate.py').read_text())
        fn = next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='math_score')
        scope = {}
        exec(compile(ast.Module(body=[fn],type_ignores=[]),'course_math_score','exec'),scope)
        math_score = scope['math_score']
    policy = dict(temperature=0.7,top_p=0.8,top_k=20,min_p=0.0,
                  presence_penalty=0.0,frequency_penalty=0.0,repetition_penalty=1.0)
    summaries = []
    counts = {}
    hashes = {}
    mismatches = []
    replay = {}
    for task,key,size,budget in [('math','unique_id',500,4096),('ifeval','key',541,3072)]:
        if task not in args.benchmarks:
            continue
        source = read(assets/f'{task}.jsonl')
        assert len(source)==size and len({r[key] for r in source})==size
        indices = {r[key]:i for i,r in enumerate(source)}
        items = {r[key]:r for r in source}
        baseline = None
        for arm in args.arms:
            path = args.scores/f'{arm}-{task}.jsonl'
            hashes[path.name] = sha(path)
            rows = read(path)
            assert len(rows)==4*size,(path,'row count')
            by_draw = {(r['id'],r['draw']):r for r in rows}
            assert len(by_draw)==4*size,(path,'duplicate draws')
            assert set(by_draw)=={(qid,d) for qid in items for d in range(4)}
            protocol = {}
            for r in rows:
                qid,draw = r['id'],r['draw']
                original = items[qid]
                prompt = original['problem']+'\n'+r'Show your work and put the final answer in \boxed{}.' if task=='math' else original['prompt']
                seed = int.from_bytes(hashlib.sha256(f'42/{task}/{indices[qid]}/{draw}'.encode()).digest()[:4],'big')
                assert r['variant']==arm and r['benchmark']==task
                assert r['prompt']==prompt and r['budget']==budget and r['seed']==seed
                assert r['sampling']==policy
                assert type(r['correct']) is bool and type(r['response_tokens']) is int
                assert 0 < r['response_tokens'] <= budget
                assert r['finish_reason'] in ('stop','length')
                if task=='math':
                    assert r['level']==original['level'] and r['answer']==original['answer']
                else:
                    assert r['instruction_ids']==original['instruction_id_list']
                    assert len(r['instruction_pass'])==len(r['instruction_ids'])
                    assert all(type(x) is bool for x in r['instruction_pass'])
                    assert all(r['instruction_pass'])==r['correct']
                protocol[qid,draw] = {k:r.get(k) for k in ('prompt','seed','sampling','budget','level')}
            if baseline is not None: assert protocol==baseline
            baseline = protocol
            successes = {qid:sum(by_draw[qid,d]['correct'] for d in range(4)) for qid in items}
            counts[task,arm] = successes
            rates = {f'pass@{k}':float(sum((Fraction(1)-Fraction(math.comb(4-c,k),math.comb(4,k))
                                          for c in successes.values()),Fraction())/size)
                     for k in (1,2,4)}
            summaries.append(dict(variant=arm,benchmark=task,questions=size,**rates))
            if not args.skip_regrade:
                bad_before = len(mismatches)
                for i,r in enumerate(rows):
                    original = items[r['id']]
                    if task=='math':
                        result = math_score(original,r['response'])
                        fields = ('correct','boxed')
                    else:
                        random.seed(str(r['id']))
                        graded = grader.test_instruction_following_strict(grader.InputExample(**original),{original['prompt']:r['response']})
                        result = {'correct':graded.follow_all_instructions,'instruction_pass':graded.follow_instruction_list}
                        fields = ('correct','instruction_pass')
                    difference = {f:{'recorded':r[f],'replayed':result[f]} for f in fields if r[f]!=result[f]}
                    if difference:
                        mismatches.append({'file':path.name,'id':r['id'],'draw':r['draw'],'difference':difference})
                    if (i+1)%250==0:
                        print(f'{path.name}: replayed {i+1}/{len(rows)}',flush=True)
                replay[path.name]={'rows':len(rows),'mismatches':len(mismatches)-bad_before}
            print(f'{path.name}: coverage and aggregation passed; {rates}',flush=True)
            (args.out/'progress.json').write_text(json.dumps({'replay':replay,'mismatches':mismatches},indent=2)+'\n')
    if (args.scores/'summary.csv').is_file():
        with (args.scores/'summary.csv').open() as f: recorded=list(csv.DictReader(f))
        lookup={(r['variant'],r['benchmark']):r for r in recorded}
        for row in summaries:
            actual=lookup[row['variant'],row['benchmark']]
            assert int(actual['questions'])==row['questions']
            for k in (1,2,4): assert math.isclose(float(actual[f'pass@{k}']),row[f'pass@{k}'],rel_tol=0,abs_tol=1e-14)
    analysis = None
    if set(args.arms)=={'original','teacher','sft','opd'} and set(args.benchmarks)=={'math','ifeval'}:
        math_items = read(assets/'math.jsonl')
        levels = {}
        for level in range(1,6):
            ids = [r['unique_id'] for r in math_items if r['level']==level]
            rates={arm:float(sum((Fraction(counts['math',arm][qid],4) for qid in ids),Fraction())/len(ids)) for arm in args.arms}
            diffs=[counts['math','sft'][qid]-counts['math','opd'][qid] for qid in ids]
            levels[str(level)]={'questions':len(ids),'pass_at_1':rates,'sft_wins':sum(d>0 for d in diffs),
                                'opd_wins':sum(d<0 for d in diffs),'ties':diffs.count(0)}
        universe=set(counts['ifeval','original'])
        orig={qid for qid,c in counts['ifeval','original'].items() if c>0}
        transitions={}
        for arm in ('sft','opd'):
            passed={qid for qid,c in counts['ifeval',arm].items() if c>0}
            transitions[arm]={'retained':len(orig&passed),'lost':len(orig-passed),
                              'gained':len(passed-orig),'still_failing':len(universe-(orig|passed))}
        analysis={'math_by_level':levels,'ifeval_transitions':transitions}
        (args.out/'independent-analysis.json').write_text(json.dumps(analysis,indent=2)+'\n')
    result={'executor':'/root/verify_p2','score_directory':str(args.scores),'arms':args.arms,'benchmarks':args.benchmarks,
            'status':'PASS' if not mismatches else 'LABEL_MISMATCH',
            'summary':summaries,'hashes':hashes,'replay':replay,'mismatches':mismatches,
            'seconds':time.monotonic()-start,'python':sys.version,
            'scoring_packages':{} if args.skip_regrade else {p:importlib.metadata.version(p) for p in pins},
            'scope':'Recorded response replay and independent aggregation; not model generation replay'}
    (args.out/'verification.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({k:v for k,v in result.items() if k!='summary'},indent=2),flush=True)
    if mismatches: raise SystemExit(1)

if __name__=='__main__': main()
