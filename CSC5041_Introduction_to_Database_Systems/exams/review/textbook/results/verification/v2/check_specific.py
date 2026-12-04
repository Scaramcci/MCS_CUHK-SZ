from pathlib import Path
import ast,types,json,itertools,hashlib,math
out=Path(__file__).resolve().parent
tree=ast.parse((out.parent/'v1/verify.py').read_text()); selected=ast.Module(body=[n for n in tree.body if isinstance(n,(ast.Import,ast.ImportFrom,ast.FunctionDef))],type_ignores=[]);m=types.ModuleType('algorithms');exec(compile(selected,'independent_algorithms','exec'),m.__dict__);m.BASE=out.parents[2]
f=m.fd(('PS','Q'),('QS','U'),('QT','W'),('PT','SW'),('PW','T'),('PTW','O'));u='PQOSTUVWX';parts=['PQSXO','QSUW','QTOV']
# Use full projection, then greedily remove redundant FDs without altering full closure.
def reduce(f):
 f=list(f)
 for x,y in list(f):
  if (x,y) not in f:continue
  others=f.copy();others.remove((x,y))
  if y<=m.clo(x,others):f.remove((x,y))
 return f
projections={r:m.proj(r,f) for r in parts}
bases={r:reduce(p) for r,p in projections.items()}
g=sum(projections.values(),[])
loss,hist=m.chase(u,parts,f)
def fmt(fs):return [''.join(sorted(x))+'->'+''.join(sorted(y)) for x,y in fs]
print('Projection bases:',{r:fmt(b) for r,b in bases.items()})
print('lossless',loss,'preserve',m.preserve(parts,f))
print('closure original LHS under union projections:',{''.join(sorted(x)):''.join(sorted(m.clo(x,g))) for x,y in f})
print('chase cols',sorted(u),'states',hist)
# The final chased tableau is itself a finite relation satisfying F and witnesses lossy join.
rows=hist[-1];cols=sorted(u);di=[dict(zip(cols,row)) for row in rows]
def satisfies(rows,f):
 return all(not all(a[k]==b[k] for k in x) or all(a[k]==b[k] for k in y) for a,b in itertools.product(rows,repeat=2) for x,y in f)
def project_rows(rows,attrs):
 attrs=sorted(attrs)
 return [dict(zip(attrs,v)) for v in sorted(set(tuple(r[a] for a in attrs) for r in rows))]
def join(l,r):
 out=[]
 for a,b in itertools.product(l,r):
  if all(a[k]==b[k] for k in a.keys()&b.keys()):out.append(a|b)
 return out
joined=[{}]
for p in parts:joined=join(joined,project_rows(di,p))
all_a={a:'a'+a for a in cols}
assert satisfies(di,f)
assert all_a in joined and all_a not in di
# Numeric re-labeling by column: distinguished 0, every private symbol unique 1,2,...
numeric=[];maps={a:{v:i for i,v in enumerate(sorted({r[a] for r in di},key=lambda x:(not x.startswith('a'),x)))} for a in cols}
for r in di:numeric.append({a:maps[a][r[a]] for a in cols})
assert satisfies(numeric,f)
res={'input_hashes':{str(p.name):hashlib.sha256(p.read_bytes()).hexdigest() for p in [m.BASE/'chapters/11.tex',m.BASE/'chapters/13.tex',m.BASE/'chapters/14.tex']},'full_projection':{r:fmt(p) for r,p in projections.items()},'projection_bases':{r:fmt(p) for r,p in bases.items()},'basis_equivalent':{r:all(m.clo(x,projections[r])==m.clo(x,bases[r]) for x in m.subsets(r)) for r in parts},'lossless':loss,'dependency_preserving':m.preserve(parts,f),'union_projected_closures':{''.join(sorted(x)):''.join(sorted(m.clo(x,g))) for x,y in f},'chase_columns':cols,'chase_states':hist,'counterexample':numeric,'counterexample_satisfies_original_F':satisfies(numeric,f),'joined_count':len(joined),'zero_tuple_spurious':True,'tree_layers':[12500,125,2,1],'max_internal_keys':(4096-96-8)//(8+8)}
(out/'result.json').write_text(json.dumps(res,ensure_ascii=False,indent=2))
print('numeric counterexample',numeric)
