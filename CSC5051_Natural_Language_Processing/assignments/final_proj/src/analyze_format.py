"""Post-hoc format diagnostic. Does not replace prespecified strict scoring."""
import argparse
import hashlib
import json
import re
from pathlib import Path


def main():
    p=argparse.ArgumentParser();p.add_argument('--prefix',default='formal-v1');a=p.parse_args()
    summary=json.loads(Path('results/summary/summary.json').read_text());assert summary['prefix']==a.prefix
    results=[]
    runs=[(m['method'],r['seed'],r['run']+'-eval') for m in summary['methods'] for r in m['runs']]+[(m['method'],42,m.get('run',a.prefix+'-'+m['method']+'-s42-eval')) for m in summary['base']]
    for method,seed,run in runs:
        path=f'results/raw/{run}/test.json'
        assert hashlib.sha256(Path(path).read_bytes()).hexdigest()==summary['inputs_sha256'][path]
        raw=json.loads(Path(path).read_text());correct=0;invalid=0
        for row in raw:
            match=re.match(r'^(negative|positive)\b',row['output'].strip().lower())
            pred=None if match is None else int(match.group(1)=='positive')
            correct+=pred==row['gold'];invalid+=pred is None
        results.append(dict(method=method,seed=seed,n=len(raw),prefix_correct=correct,prefix_invalid=invalid,
                            prefix_accuracy=100*correct/len(raw)))
    output=dict(status='post-hoc diagnostic; primary scoring unchanged',rule='first whitespace-stripped word, negative/positive at word boundary; continuation ignored',results=results)
    Path('results/summary/format-diagnostic.json').write_text(json.dumps(output,indent=2)+'\n')
    print(json.dumps(output,indent=2))


if __name__=='__main__':main()
