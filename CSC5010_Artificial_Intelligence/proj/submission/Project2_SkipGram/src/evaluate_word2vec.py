"""Complete KNN, SimLex and analogy evaluation with explicit OOV accounting."""
import argparse, ast, hashlib, json, random, sys, time
from pathlib import Path
from collections import defaultdict
import numpy as np
from scipy.stats import spearmanr
ROOT=Path(__file__).resolve().parents[1]

def load(path):
    with open(path) as f:
        n,d=map(int,f.readline().split());words=[];vec=[]
        for line in f:
            t=line.split();words.append(t[0]);vec.append([float(x) for x in t[1:]])
    matrix=np.array(vec,dtype=np.float32)
    assert matrix.shape==(n,d) and np.isfinite(matrix).all()
    norms=np.linalg.norm(matrix,axis=1,keepdims=True)
    return words,matrix,matrix/np.maximum(norms,1e-12)

def main():
    p=argparse.ArgumentParser();p.add_argument('model',choices=['cbow','skipgram','sgns']);p.add_argument('--run-id',required=True);p.add_argument('--student-id',default='');a=p.parse_args()
    seed=int(a.student_id) if a.student_id else 42
    path=ROOT/f'checkpoints/{a.run_id}/{a.model}.vec'
    words,vec,norm=load(path);idx={w:i for i,w in enumerate(words)}
    source=ROOT/'data/originals/Project1or2'
    tree=ast.parse((source/'evaluateCD.py').read_text())
    queries=next(ast.literal_eval(n.value) for n in tree.body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='word_list' for t in n.targets))
    allowed=np.array([not w.startswith('<') for w in words]);knn=[]
    for q in queries:
        if q not in idx:knn.append({'query':q,'oov':True});continue
        scores=norm@norm[idx[q]];scores[~allowed]=-np.inf;scores[idx[q]]=-np.inf
        order=np.argsort(-scores,kind='stable')[:10]
        knn.append({'query':q,'neighbors':[{'word':words[i],'cosine':float(scores[i])} for i in order],'mean':float(scores[order].mean())})
    pairs=[];missing=[]
    for line in (source/'simlex-999.txt').read_text().splitlines():
        parts=line.split()
        if len(parts)<3:continue
        try:gold=float(parts[2])
        except ValueError:continue
        x,y=parts[:2]
        if x not in idx or y not in idx:missing.append([x,y]);continue
        cosine=float(norm[idx[x]]@norm[idx[y]])
        pairs.append({'a':x,'b':y,'gold':gold,'cosine':cosine,'scaled':5*(cosine+1)})
    analogy=[];oov=[];category=''
    for line in (source/'analogical reasoning task.txt').read_text().splitlines():
        if line.startswith(':'):category=line[1:].strip();continue
        t=line.lower().split()
        if len(t)!=4:continue
        if any(w not in idx for w in t):oov.append({'category':category,'words':t});continue
        analogy.append({'category':category,'words':t})
    # Chunk the vocabulary search to avoid materializing all Q x V scores.
    for start in range(0,len(analogy),128):
        batch=analogy[start:start+128];ids=np.array([[idx[w] for w in r['words']] for r in batch])
        v=vec[ids[:,1]]-vec[ids[:,0]]+vec[ids[:,2]];vn=v/np.maximum(np.linalg.norm(v,axis=1,keepdims=True),1e-12)
        scores=vn@norm.T;scores[:,~allowed]=-np.inf
        for j,row in enumerate(ids):scores[j,row[:3]]=-np.inf
        pred=scores.argmax(1)
        for j,(r,k) in enumerate(zip(batch,pred)):
            r.update(prediction=words[k],correct=words[k]==r['words'][3],cosine=float(scores[j,k]))
    categories={}
    for c in dict.fromkeys(r['category'] for r in analogy+oov):
        rows=[r for r in analogy if r['category']==c];skipped=[r for r in oov if r['category']==c]
        categories[c]={'evaluated':len(rows),'oov':len(skipped),'correct':sum(r['correct'] for r in rows),'accuracy':sum(r['correct'] for r in rows)/len(rows) if rows else None}
    rng=random.Random(seed);four=rng.sample(queries,4);sample_pairs=random.Random(42).sample(pairs,min(20,len(pairs)));sample_analogy=random.Random(42).sample(analogy,min(10,len(analogy)))
    plots=[]
    for c in categories:
        rows=[r for r in analogy if r['category']==c]
        if not rows:continue
        r=random.Random(42).choice(rows);aa,bb,cc,dd=[idx[w] for w in r['words']]
        plots.append(dict(r,predicted_vector=(vec[bb]-vec[aa]+vec[cc]).tolist(),retrieved_vector=vec[idx[r['prediction']]].tolist(),target_vector=vec[dd].tolist()))
    rho,pvalue=spearmanr([r['gold'] for r in pairs],[r['cosine'] for r in pairs])
    result={'model':a.model,'vector_sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'dimension':vec.shape[1],'vocabulary':len(words),'selection_seed':seed,'other_example_seed':42,'student_id_supplied':bool(a.student_id),'queries':knn,'knn_evaluated':sum('mean' in r for r in knn),'knn_oov':[r['query'] for r in knn if r.get('oov')],'selected_queries':four,'knn_grand_mean':float(np.mean([r['mean'] for r in knn if 'mean'in r])),'simlex':{'evaluated':len(pairs),'oov':len(missing),'spearman':float(rho),'pvalue':float(pvalue),'sample':sample_pairs},'analogy':{'evaluated':len(analogy),'oov':len(oov),'correct':sum(r['correct'] for r in analogy),'accuracy':sum(r['correct'] for r in analogy)/len(analogy),'categories':categories,'sample':sample_analogy,'plots':plots},'source_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}
    out=ROOT/'results'/a.run_id;dest=out/('evaluation.json' if not a.student_id else 'evaluation-personalized.json');dest.write_text(json.dumps(result,indent=2))
    raw=ROOT/'data/evaluations'/a.run_id;raw.mkdir(parents=True,exist_ok=True)
    (raw/'all_pairs.json').write_text(json.dumps(pairs,indent=2));(raw/'all_analogies.json').write_text(json.dumps(analogy,indent=2));(raw/'oov.json').write_text(json.dumps({'simlex':missing,'analogy':oov},indent=2))
    print(json.dumps({k:v for k,v in result.items() if k not in ['queries','analogy','simlex']},indent=2))
    print('SimLex:',len(pairs),'rho',rho,'OOV',len(missing));print('Analogy:',len(analogy),'correct',result['analogy']['correct'],'accuracy',result['analogy']['accuracy'],'OOV',len(oov))
if __name__=='__main__':main()
