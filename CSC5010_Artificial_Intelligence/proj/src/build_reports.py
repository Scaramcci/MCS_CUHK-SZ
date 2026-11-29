"""Reports and figures are generated solely from saved experiment outputs."""
import json,re,html,sys,textwrap
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
ROOT=Path(__file__).resolve().parents[1];REPORT=ROOT/'report';ASSETS=REPORT/'assets';LOGS=REPORT/'logs'
IDENTITY=json.loads((ROOT/'local_artifacts/submission_identity.json').read_text())
for p in [REPORT,ASSETS,LOGS]:p.mkdir(parents=True,exist_ok=True)
plt.rcParams.update({'font.size':10,'axes.spines.top':False,'axes.spines.right':False})
def read(p):return json.loads((ROOT/p).read_text())
def e(x):return html.escape(str(x))
def p(x):return '<p>'+x+'</p>'
def h(x):return '<h2>'+x+'</h2>'
def h3(x):return '<h3>'+x+'</h3>'
def table(headers,rows):
 return '<table><thead><tr>'+''.join('<th>'+e(c)+'</th>' for c in headers)+'</tr></thead><tbody>'+''.join('<tr>'+''.join('<td>'+e(c)+'</td>' for c in row)+'</tr>' for row in rows)+'</tbody></table>'
def image(name,caption):return f'<figure><img src="assets/{name}"><figcaption>{caption}</figcaption></figure>'
def savefig(name):plt.savefig(ASSETS/name,dpi=150,bbox_inches='tight');plt.close()
def doc(title,body,name):
 css='''@page{size:A4}body{font-family:"Noto Sans", "Noto Sans CJK SC",sans-serif;color:#182433;font-size:10pt;line-height:1.48}h1{font-size:27pt;color:#163b60;line-height:1.15;margin-top:20px}h2{font-size:16pt;color:#163b60;border-bottom:1px solid #cbd5e1;padding-bottom:5px;break-after:avoid}h3{font-size:11.5pt;break-after:avoid}p{margin:7px 0}table{border-collapse:collapse;width:100%;font-size:8.5pt;margin:10px 0}td,th{border-bottom:1px solid #d8e0e9;padding:5px 6px;text-align:left;vertical-align:top}th{background:#edf3f8}tr{break-inside:avoid}figure{margin:15px 0;break-inside:avoid}img{max-width:100%;max-height:220mm;object-fit:contain}figcaption{font-size:8pt;color:#526174}pre,code{font-family:"DejaVu Sans Mono",monospace;font-size:8pt;white-space:pre-wrap;overflow-wrap:anywhere}.page{break-before:page}.pair{break-inside:avoid;margin-bottom:13px}.lead{font-size:12pt}.meta{color:#526174}.small{font-size:8pt}a{color:#205c93}'''
 content=f'<!doctype html><html lang="en"><meta charset="utf-8"><title>{e(title)}</title><style>{css}</style><body><div class="meta">CSC5010 · Artificial Intelligence · 2026</div><h1>{e(title)}</h1><p>Name: {e(IDENTITY["name"])} &nbsp; Student ID: {e(IDENTITY["student_id"])}</p>'+body+'</body></html>'
 (REPORT/name).write_text(content.replace('<div class="page"></div>', ''))

def prepare_logs():
 for file in sorted((ROOT/'results').glob('*-console.txt')):
  if not any(s in file.name for s in ['cbow-','skipgram-','sgns-','transformer-','bert-']):continue
  run=file.name.replace('-console.txt','');meta=ROOT/'results'/run/'run.json'
  if not meta.exists() or read(meta.relative_to(ROOT)) .get('status')!='completed':continue
  text=re.sub(r'/home/[^/\s]+', '[HOME]', file.read_text())
  evaluation=ROOT/'results'/run/'evaluation-personalized-console.txt'
  if not evaluation.exists():evaluation=ROOT/'results'/run/'evaluation-console.txt'
  if evaluation.exists():text+='\nEVALUATION OUTPUT (separate evaluation command; same exported vectors)\n'+evaluation.read_text()
  lines=[]
  for line in text.splitlines():
   if ('it/s]' in line or 'examples/s]' in line) and '100%' not in line:continue
   if not line.strip():continue
   # Only collapse terminal progress rewrites; preserve all output values.
   lines.extend(textwrap.wrap(line,width=115,replace_whitespace=False,drop_whitespace=False) or [''])
  for i in range(0,len(lines),44):
   name=f'{run}-output-{i//44+1:02d}'
   body='\n'.join(lines[i:i+44])
   (LOGS/(name+'.html')).write_text('<!doctype html><meta charset="utf-8"><style>body{margin:25px;background:#fff;color:#192b40;font:16px "DejaVu Sans Mono","Noto Sans CJK SC",monospace}h1{font:22px sans-serif}pre{white-space:pre-wrap;word-break:break-all;line-height:1.35}</style><h1>'+e(run)+' · saved stdout · part '+str(i//44+1)+'</h1><div>Actual run output; overwritten progress updates collapsed. Local home paths redacted; no result values altered.</div><pre>'+e(body)+'</pre>')

def log_appendix(runs):
 s='<div class="page"></div>'+h('Appendix: captured run output')+p('The following images are Chromium screenshots of the saved stdout viewer. Repeated in-place progress updates are collapsed; epoch results, final evaluations and practical examples are retained. Complete console files are included with the submission, with local home paths redacted.')
 for run in runs:
  for f in sorted(ASSETS.glob(run+'-output-*.png')):s+=image(f.name,e(f.stem))
 return s

def common():
 return p('Experiments ran locally on an NVIDIA GeForce RTX 4090 Laptop GPU (16 GB), Python 3.10.21 and PyTorch 2.14.1+cu130. Random seed 42 was fixed for Python, NumPy and PyTorch. Dataset files, source hashes, exact launch arguments and completion status are recorded in the accompanying run metadata. GPU arithmetic can differ across software and hardware versions.')

SEMANTICS={
'collect':'Collect and save overlap when accumulating resources; save also means prevent loss, so the overlap is substantial but not identity.',
'floor':'Floor and ceiling are opposite room surfaces. They share a domain without being synonyms, explaining the low human similarity.',
'apparent':'Apparent and obvious both concern what is readily perceived, although apparent can also mean merely seeming.',
'death':'A catastrophe can cause death, but one is a disastrous event and the other is the ending of life. Association does not imply equivalence.',
'corporation':'A corporation is a business entity; business also denotes commercial activity more broadly. Their strong semantic overlap is relevant to Reuters financial news.',
'wealth':'Wealth and poverty are opposing economic conditions. Shared financial contexts can make distributional vectors close despite low similarity.',
'tower':'A bell can occur in a tower. This is a location/object association rather than an interchangeable meaning.',
'sea':'Sea and ocean denote closely related large bodies of salt water; the high reference score reflects that near-synonymy.',
'create':'Create and build both describe bringing something into existence, with build often emphasizing construction.',
'navy':'Navy and army are parallel military branches. They share a superordinate category but differ in operational domain.',
'agree':'Agree denotes assent; please denotes satisfaction or a polite request. Interpersonal contexts provide some association without equivalence.',
'dinner':'Chicken can be served for dinner, but a food item and a meal are distinct concepts.',
'big':'Big and broad overlap in size, but broad usually specifies width or scope rather than overall magnitude.',
'large':'Large and big are close synonyms for size, accounting for the very high human score.',
'winter':'Winter and summer are contrasting seasons. Similar grammatical contexts can obscure their low synonym similarity.',
'pain':'Pain is an unpleasant experience; harm is damage that can cause it. Their causal relationship supports partial similarity.',
'cloud':'Clouds are a component and indicator of weather; the words have a part/domain relation rather than matching meanings.',
'understand':'Understand and know share a cognitive meaning, but understanding emphasizes comprehension and knowing can mean possession of information.',
'owe':'Owe and lend describe different roles in a debt relation. A financial corpus can associate them despite low interchangeability.',
'nice':'Nice is a broad positive judgment, while generous specifically describes willingness to give. Generosity is one way of being nice.'}

KNN_COMMENTS={'cbow': {'take': 'Bring, provide and make are action verbs that can occupy related grammatical contexts, while alter and face reflect other common constructions. These associations are useful for distributional similarity, but are not interchangeable meanings of take.', 'saturday': 'December, sept and 1982 provide temporal associations, but the highest-ranked accent and several unrelated tokens do not denote weekdays. The neighborhood captures a mixture of date-related news contexts and unrelated associations rather than a coherent weekday category.', 'win': 'Defend has a competition-related connection to win; approve and maximise can occur in goal-oriented business or political contexts. Most neighbors are verbs rather than direct synonyms such as prevail, illustrating grammatical and topical similarity alongside the target meaning.', 'man': 'The returned names, abbreviations and number 628 do not form a set of human-person synonyms. A mean cosine of about 0.460 therefore reflects neighborhood geometry rather than convincing semantic equivalence for the everyday sense of man.'}, 'skipgram': {'take': 'Took, the past tense of take, is the strongest neighbor and provides a clear morphological connection. Examine, alter and provide share some verbal contexts, while the unrelated items show that morphological similarity does not extend uniformly across the entire top ten.', 'saturday': 'Weekend, friday and tuesday identify the intended temporal category; est and gmt also relate to news timestamps. Infill and blew rank above these more interpretable neighbors, so the list mixes useful temporal structure with unrelated associations.', 'win': 'Maximise shares a goal-achievement association; want and intend concern intended outcomes, while approve and overshadow occur in related reporting contexts. These are contextual connections rather than direct synonyms, despite cosine scores near 0.5.', 'man': 'Proper names such as karnosky and heidweiler, abbreviations and a number dominate the neighborhood. These may share news contexts with references to people, but housebuilding and elevator are not semantic equivalents of man; the list should not be read as a synonym set.'}, 'sgns': {'take': 'Steps and action match the frequent constructions take steps and take action; advantage and place similarly form common phrases with take. This coherent collocational structure explains the high cosine neighborhood, while distinguishing words used together from words with identical meanings.', 'saturday': 'When, ending, september and end have temporal associations. Observers, facilitate and epitope do not name days or close temporal alternatives, so the retrieved neighborhood is less coherent as a weekday category than the ordinary Skip-Gram example.', 'win': 'The misspelling becasue and several name-like tokens rank highest. Spark and overshadow can occur in event reporting but do not directly express winning. These results do not establish a coherent victory-related neighborhood; corpus-specific co-occurrence is a possible explanation rather than a verified causal account.', 'man': 'Rupiah is a currency, ankara a place name, and 694 a number; none is a synonym for man. Their retrieval shows that cosine proximity alone does not guarantee the intended everyday concept. This example complements the more interpretable collocations observed for take.'}}

def word_reports():
 ev={m:read(f'results/{m}-20261129/evaluation-personalized.json') for m in ['cbow','skipgram','sgns']}
 for m,r in ev.items():
  for q in r['selected_queries']:
   rec=next(v for v in r['queries'] if v['query']==q)
   fig,ax=plt.subplots(figsize=(6.5,3.2));ax.barh([v['word'] for v in rec['neighbors']][::-1],[v['cosine'] for v in rec['neighbors']][::-1],color='#326a96');ax.set_xlabel('Cosine similarity');ax.set_title(f'{m.upper()}: {q} — top 10');ax.set_xlim(0,1);savefig(f'{m}-knn-{q}.png')
  for n,row in enumerate(r['analogy']['plots']):
   fig,ax=plt.subplots(figsize=(7,2.5));x=np.arange(1,65);ax.plot(x,row['predicted_vector'],lw=1,label='B − A + C');ax.plot(x,row['retrieved_vector'],lw=1,label='Retrieved: '+row['prediction']);ax.plot(x,row['target_vector'],lw=.8,alpha=.6,ls='--',label='Target: '+row['words'][3]);ax.set_xlabel('Embedding dimension');ax.set_ylabel('Coordinate');ax.legend(fontsize=8,ncol=3);ax.set_title(row['category']+': '+' : '.join(row['words']),fontsize=10);savefig(f'{m}-analogy-{n:02d}.png')
 for project,models in [(1,['cbow']),(2,['skipgram','sgns'])]:
  title='Project 1: Continuous Bag of Words' if project==1 else 'Project 2: Skip-Gram and Negative Sampling'
  s=h('1. Objective and implementation')+p('Learn 64-dimensional word representations from the NLTK Reuters corpus, then measure neighborhood structure, agreement with human word similarity and analogy completion. CBOW predicts a center word from the mean of its four surrounding vectors; ordinary Skip-Gram predicts each context token from the center vector. Both use full-vocabulary softmax and negative log-likelihood. The comparison below uses the same vocabulary and evaluation cases.')
  s+=common()+p('The teacher-linked HIT-SCIR implementation supplies the model and dataset construction. All Reuters sentences are lowercased; the vocabulary retains tokens occurring at least once and adds boundary, padding and unknown symbols. Context radius is two, embedding dimension 64, batch size 1024, Adam learning rate 0.001, and training lasts ten epochs. CBOW skips sentences without a complete context window. No evaluation score selects an epoch.')
  s+=p('The SGNS extension draws ten negative words per context from normalized unigram frequency raised to 0.75. Batched rejection sampling excludes positive contexts while preserving the intended conditional distribution; padding positions are masked out of the positive and negative losses. The exported representation is the sum of the learned word and context vectors. These two efficiency/correctness edits are documented relative to the teacher-linked SGNS file; CBOW and ordinary Skip-Gram training code is unchanged.')
  s+=p('Each .vec file starts with vocabulary size and dimension, followed by one word and 64 coordinates per line. Evaluation uses the exported four-decimal vectors, so every reported result can be recalculated directly from the submitted embedding. The original training programs save embeddings rather than full optimizer checkpoints.')
  s+=h('2. Training and evaluation summary')
  rows=[]
  for m,r in ev.items():
   log=(ROOT/f'results/{m}-20261129-console.txt').read_text();loss=re.findall(r'Loss: ([\d.]+)',log)
   run=read(f'results/{m}-20261129/run.json')
   rows.append([m.upper(),r['vocabulary'],loss[0],loss[-1],f"{(run['finished']-run['started'])/60:.2f}",f"{r['knn_grand_mean']:.4f}",f"{r['simlex']['spearman']:.4f}",f"{100*r['analogy']['accuracy']:.3f}%"])
  s+=table(['Model','Vocab','Initial loss sum','Final loss sum','Minutes','KNN mean','Spearman','Analogy'],rows)
  s+=p('Loss values are sums of per-batch mean losses printed by the supplied programs. They demonstrate optimization within each model; different numbers of training examples and different objectives make cross-model loss magnitudes unsuitable for ranking. KNN similarity measures neighborhood concentration, Spearman measures rank agreement, and analogy accuracy requires exact word recovery.')
  s+=h('3. K-nearest-neighbor evaluation')+p('For every one of the 50 assigned query words, rank all ordinary vocabulary tokens by cosine similarity, explicitly exclude the query itself and special tokens, and retain ten neighbors. Compute each query mean and then the mean over covered queries. The complete neighbors and scores are included in evaluation.json. The assigned query realm is absent from Reuters and is explicitly marked OOV. No vector or neighbors are fabricated for it; the aggregate mean uses the 49 covered queries (coverage 49/50).')
  s+=p(f"The four illustrated queries are sampled without replacement from the teacher's ordered 50-word list using Python random.Random({e(IDENTITY['student_id'])}).sample(word_list, 4): "+', '.join(ev['cbow']['selected_queries'])+'. This student-ID seed controls the KNN illustration selection. Training and the separate SimLex/analogy display samples retain seed 42.')
  s+=table(['Query']+[m.upper()+' mean' for m in models],[[row['query']]+[(f"{next(x for x in ev[m]['queries'] if x['query']==row['query'])['mean']:.4f}" if not row.get('oov') else 'OOV') for m in models] for row in ev['cbow']['queries']])
  for q in ev['cbow']['selected_queries']:
   s+=h3('Illustrated query: '+q)
   for m in models:
    r=next(x for x in ev[m]['queries'] if x['query']==q);s+=image(f'{m}-knn-{q}.png',f'{m.upper()} query {q}; mean cosine {r["mean"]:.4f}.')
    neighbors=', '.join(x['word'] for x in r['neighbors'][:5])
    comments=KNN_COMMENTS[m]
    s+=p(f'<b>{m.upper()}.</b> The first five retrieved tokens are {e(neighbors)}. '+comments[q])
  s+='<div class="page"></div>'+h('4. SimLex-999: paired interpretation')+p('The supplied file contains 999 scored pairs. Both words must occur in the trained vocabulary: 680 pairs are evaluated and 319 are excluded as OOV, never replaced with an unknown vector. Spearman correlation is computed over all 680 covered pairs. Twenty covered pairs are sampled with seed 42, identically for all models. The display score is 5(cosine + 1); it maps [-1,1] to [0,10] without claiming calibrated human judgments.')
  for c,g in zip(ev['cbow']['simlex']['sample'],ev['skipgram']['simlex']['sample']):
   assert (c['a'],c['b'])==(g['a'],g['b'])
   s+='<section class="pair">'+h3(f"{e(c['a'])} / {e(c['b'])} — human score {c['gold']:.2f}")
   for m,r in [('CBOW',c),('Skip-Gram',g)]:
    delta=r['scaled']-r['gold'];direction='above' if delta>0 else 'below'
    s+=p(f'<b>{m}.</b> Cosine {r["cosine"]:.4f}; scaled score {r["scaled"]:.3f}, {abs(delta):.3f} {direction} the human score. '+(SEMANTICS[c['a']] if m=='CBOW' else ('The model assigns '+('a comparatively close' if abs(delta)<1 else 'a different')+' degree of similarity to this same relation. '+('This preserves much of the reference judgment for this pair.' if abs(delta)<1 else 'Context prediction can retain association or grammatical similarity even when the reference emphasizes synonymy.'))))
   dc=abs(c['scaled']-c['gold']);dg=abs(g['scaled']-g['gold']);better='CBOW' if dc<dg else 'Skip-Gram'
   s+=p(f'<b>Comparison.</b> Absolute display-score errors are {dc:.3f} for CBOW and {dg:.3f} for Skip-Gram; {better} is closer for this pair. This pairwise comparison is separate from the aggregate Spearman ranking statistic.')+'</section>'
  s+=h('5. Analogy reasoning')+p('For A:B :: C:D, compute v̂ = v(B) − v(A) + v(C) from exported vectors and retrieve the vocabulary word with highest cosine to v̂, excluding A, B, C and special symbols. A result is correct only if the retrieved token exactly equals D. All four words must be covered. Of 19,544 questions, 8,591 are evaluated and 10,953 are OOV; the reported accuracy uses the covered denominator.')
  s+=table(['Category']+[m.upper()+' correct / covered' for m in models],[[c]+[f"{ev[m]['analogy']['categories'][c]['correct']} / {ev[m]['analogy']['categories'][c]['evaluated']}" for m in models] for c in ev['cbow']['analogy']['categories']])
  for m in models:
   s+=h3(m.upper()+': ten sampled questions')+table(['A : B :: C : D','Prediction','Correct'],[[' : '.join(r['words']),r['prediction'],r['correct']] for r in ev[m]['analogy']['sample']])
   s+=p('The sampled examples are a fixed random display, not hand-picked successes. Their correctness follows exact string matching. The category results above use every covered question, including any correct answers absent from this small display.')
   for n,r in enumerate(ev[m]['analogy']['plots']):s+=image(f'{m}-analogy-{n:02d}.png',f'{m.upper()} — {e(r["category"])}. Solid lines: predicted and retrieved vectors; dashed: target vector. Retrieval cosine {r["cosine"]:.4f}; correct={r["correct"]}.')
  s+=h('6. Interpretation')+p('The experiments distinguish three properties of an embedding: locally similar contexts, agreement with human synonym judgments, and recoverable relational offsets. Moderate neighborhood similarity does not guarantee either of the latter. Reuters is a domain-specific corpus, and this implementation retains rare tokens with no frequency filtering or subsampling. The measured coverage and exact-match results should therefore accompany every comparison. One training seed supports this run comparison, not a claim of statistical superiority across random initializations.')
  s+=h('Sources and reproduction')+p('Teacher materials: projects1and2-details.pdf, Project 1 and 2 Evaluations.pdf, Project_1_and_2_evaluation_Yue_Lin.pdf, Analogy Reasoning Evaluation details.pdf and Read Me.txt inside Project1or2.rar. Source implementation: <a href="https://github.com/HIT-SCIR/plm-nlp-code">HIT-SCIR/plm-nlp-code, chapter 5</a>. The original license is retained. See README.md for exact commands and the distinction between student-ID KNN selection seed and training seed.')
  s+=log_appendix([m+'-20261129' for m in models]);doc(title,s,f'Project{project}_Report.html')

def transformer_report():
 runs={t:f'transformer-{t}-20261129' for t in ['A','B']};metrics={t:read(f'results/{r}/metrics.json') for t,r in runs.items()};meta={t:read(f'results/{r}/run.json') for t,r in runs.items()}
 preds={t:read(f'data/predictions/{r}/predictions.json') for t,r in runs.items()}
 s=h('1. Controlled preprocessing comparison')+p('Train the supplied character-level Transformer to classify Chinese news titles. Task A uses the original title text; Task B removes Unicode punctuation and whitespace. Both models use the same retained train/dev/test records, initialization seed, architecture and six-epoch schedule. This isolates the preprocessing policy at the experiment level; changed token vocabularies and optimization paths mean individual predictions do not identify a unique causal mechanism.')
 s+=common()+h('2. Data audit and model')
 s+=p('The teacher archive contains 45,000 training, 2,500 development and 2,500 test rows. Raw titles have 101 within-train duplicates, one within-dev duplicate, 16 train/dev overlaps and three train/test overlaps. To meet the explicit no-shared-content requirement, retain every test row, retain the first unique cleaned title in dev unless it occurs in test, then do the same for train against both held-out sets. Cleaning is used only as a leakage key for this audit; Task A still receives its original text. No test labels tune the model or preprocessing.')
 s+=table(['Split','Original rows','Retained rows'],[[k,meta['A']['splits'][k]['original'],meta['A']['splits'][k]['retained']] for k in ['train','dev','test']])
 s+=p('After this common filtering, no cleaned title appears in more than one split. The test set is retained at 2,500 rows. It contains 500 Finance, 1,000 Education and 1,000 Entertainment labels, with zero examples in the other seven classes. The reported test accuracy therefore measures this supplied distribution, not balanced ten-class performance. The model still has ten outputs and is trained on all represented training classes.')
 s+=table(['Setting','Value'],[['Embedding / model width',300],['Encoder blocks / attention heads','2 / 5'],['Head dimension',60],['Feed-forward hidden width',1024],['Dropout',0.5],['Maximum characters',32],['Classifier','Flatten 32 × 300 states, linear to 10 classes'],['Optimizer / learning rate','Adam / 0.0005'],['Batch size / epochs','128 / 6'],['Initialization and shuffle seed',42],['Vocabulary construction','Training split only, at most 10,000 characters + UNK/PAD']])
 s+=p('Scaled dot-product attention computes softmax(QKᵀ/√dₖ)V. Independent heads learn different relations among character positions; sinusoidal position encoding distinguishes order, and residual connections with layer normalization stabilize each attention/feed-forward block. The original head reshape mixed sequence and head coordinates. The working copy explicitly transforms [batch, length, heads, head-width] to [batch, heads, length, head-width] and reverses that operation after attention. A standard DataLoader replaces the original remainder calculation, preserving every final partial batch. Loss is accumulated per example, not averaged equally over unequal batch sizes. These fixes apply identically to A and B. The supplied flattening classifier and unmasked padding behavior are retained.')
 s+=h('3. Six-epoch results')
 rows=[]
 for t in ['A','B']:
  for r in metrics[t]['history']:rows.append([t,r['epoch'],f"{r['train_loss']:.4f}",f"{100*r['train_accuracy']:.2f}%",f"{r['validation']['loss']:.4f}",f"{100*r['validation']['accuracy']:.2f}%"])
 s+=table(['Task','Epoch','Train loss','Train accuracy','Dev loss','Dev accuracy'],rows)
 fig,axs=plt.subplots(1,2,figsize=(8,3))
 for t in ['A','B']:
  hist=metrics[t]['history'];axs[0].plot(range(1,7),[x['validation']['loss'] for x in hist],marker='o',label=t);axs[1].plot(range(1,7),[x['validation']['accuracy'] for x in hist],marker='o',label=t)
 for ax,title in zip(axs,['Development loss','Development accuracy']):ax.set_xlabel('Epoch');ax.set_title(title);ax.legend()
 savefig('transformer-curves.png');s+=image('transformer-curves.png','Six fixed epochs; no checkpoint selected from test performance.')
 s+=table(['Task','Test loss','Test correct / total','Test accuracy','Misclassified'],[[t,f"{metrics[t]['test']['loss']:.6f}",f"{sum(r['label']==r['prediction'] for r in preds[t])} / 2500",f"{100*metrics[t]['test']['accuracy']:.2f}%",sum(r['label']!=r['prediction'] for r in preds[t])] for t in ['A','B']])
 s+=p('On the supplied test set, removing punctuation and whitespace changes accuracy from 90.48% to 88.04%, a difference of −2.44 percentage points, with cross-entropy increasing from 0.3371 to 0.4125. Thus this particular preprocessing policy does not improve the final-epoch result. Punctuation can mark quoted phrases, parentheses and title structure; deleting it also shifts positions before the fixed-length classifier. A separate multi-seed experiment would be needed to estimate how consistently this difference occurs.')
 names=['Finance','Property','Stocks','Education','Tech','Society','Politics','Sports','Games','Entertainment']
 for t in ['A','B']:
  cm=np.array(metrics[t]['test']['confusion_matrix']);fig,ax=plt.subplots(figsize=(7,5));im=ax.imshow(cm,cmap='Blues');ax.set_xticks(range(10),names,rotation=45,ha='right');ax.set_yticks(range(10),names);ax.set_xlabel('Predicted class');ax.set_ylabel('True class');ax.set_title('Task '+t+' confusion matrix')
  for i in range(10):
   for j in range(10):ax.text(j,i,str(cm[i,j]),ha='center',va='center',fontsize=7,color='white' if cm[i,j]>500 else '#233345')
  savefig('transformer-'+t+'-confusion.png');s+=image('transformer-'+t+'-confusion.png','Rows are true labels, columns are predictions; empty rows reflect absent test classes.')
 s+='<div class="page"></div>'+h('4. Directional error analysis')+p('The complete taskA.misclassified and taskB.misclassified files are included, with original title, original test-row ID, true label and prediction. There are 85 cases wrong in A but correct in B, and 146 correct in A but wrong in B. The following are the first three cases in each set difference in original test order, rather than a selection chosen for particularly persuasive explanations.')
 explanations=[
 '“法语系”, “毕业生” and “深造” directly identify education. The title also contains “浙商”, which can resemble a commerce cue. Removing the colon changes positional context and B recovers the education label. This is a plausible cue-level reading, not proof that the colon alone caused the error.',
 '“托福口语” names an English-language examination topic. The colon separates a generic introductory phrase from that cue. B assigns Education rather than Stocks; punctuation removal changes both the training representation and this title, so the contrast should not be attributed to one character with certainty.',
 'The title includes “游戏盘” but concerns a university admission notice and campus orientation. B predicts Education where A follows a Games association. Whitespace removal may strengthen adjacent educational cues, while the observed change also includes retraining effects.',
 'A title about a food trip to New Zealand is assigned Education by the provided dataset, which may reflect its source section. B predicts Games. Removing the parentheses in “(组图)” changes a publishing-format cue, but the title itself has an indirect relationship to the gold category, making this an ambiguous example.',
 'The headline combines the air force with Tsinghua University and training flight cadets. Education and Politics are plausible topical associates, but the supplied label is Education. After removal of whitespace, B predicts Politics; the example shows competition between institutional and teaching cues.',
 'The quoted phrase “战略任务” is used figuratively for having children. Removing quotation marks removes an explicit indication of nonliteral language and B predicts Games. The supplied Education category is retained as ground truth; the explanation is a hypothesis about cues, not an attention attribution.'
 ]
 index=0
 for direction in ['A_wrong','B_wrong']:
  rows=[(a,b) for a,b in zip(preds['A'],preds['B']) if ((a['label']!=a['prediction'] and b['label']==b['prediction']) if direction=='A_wrong' else (a['label']==a['prediction'] and b['label']!=b['prediction']))]
  s+=h3('A wrong → B correct' if direction=='A_wrong' else 'A correct → B wrong')
  for a,b in rows[:3]:
   s+=p('<b>'+e(a['id'])+' · '+e(a['text'])+'</b>')+p(f"Gold: {names[a['label']]}; A: {names[a['prediction']]}; B: {names[b['prediction']]}. "+explanations[index]);index+=1
 s+=h('5. Practical classification examples')+p('The five longer examples provided in run.py are classified below. Inputs are truncated to the same first 32 characters as training; these demonstrations do not have supplied evaluation labels.')
 for t,run in runs.items():
  s+=h3('Task '+t)
  for r in read(f'data/predictions/{run}/examples.json'):s+=p(e(r['text'])+'<br><b>Prediction: '+e(r['class'])+'</b>')
 s+=h('Conclusion and sources')+p('Both six-epoch runs produced complete held-out predictions, confusion matrices and error files. Keeping the original text gives the higher accuracy in this controlled run. The three-class composition of the supplied test set defines the scope of that result. Sources: Transformer3.pdf p. 1; Project 3-theory-run-requirements1.pdf pp. 3 and 18–22; TransformerALL.zip. Source corrections and input hashes are recorded alongside the run metadata.')
 s+=log_appendix(list(runs.values()));doc('Project 3: Transformer Text Classification',s,'Project3_Report.html')

def bert_report():
 runs={'mrpc':'bert-mrpc-mirror-20261129','sst2':'bert-sst2-20261129'};met={t:read(f'results/{r}/metrics.json') for t,r in runs.items()};meta={t:read(f'results/{r}/run.json') for t,r in runs.items()}
 s=h('1. Fine-tuning BERT-mini')+p('Fine-tune the teacher-specified four-layer BERT-mini on two tasks: paraphrase classification with MRPC and binary sentiment classification with SST-2. Starting from pretrained parameters transfers contextual representations to each labeled task. A two-class classification head uses the pooled sentence representation; all model parameters are fine-tuned for two epochs.')+common()
 s+=p('The source model is prajjwal1/bert-mini, revision '+e(meta['mrpc']['model_revision'])+'. The bert-base-uncased WordPiece tokenizer matches the teacher scripts. Data are the public nyu-mll/glue configurations. Direct access failed in this session; the same repository resources were retrieved through hf-mirror.com, with revisions, dataset fingerprints and file hashes preserved. No test labels were used.')
 s+=table(['Setting','MRPC','SST-2'],[['Training examples',meta['mrpc']['counts']['train'],meta['sst2']['counts']['train']],['Validation examples',meta['mrpc']['counts']['validation'],meta['sst2']['counts']['validation']],['Epochs',2,2],['Batch size',32,32],['Initial learning rate','0.00003','0.00003'],['Maximum tokens',100,64],['Warmup ratio',0,0.1],['Optimizer','AdamW','AdamW'],['Scheduler','Linear decay','Linear decay'],['Random seed',42,42],['Transformers / Datasets','4.57.3 / 4.4.1','4.57.3 / 4.4.1']])
 s+=p('MRPC encodes both sentences with segment IDs and attention masks. SST-2 encodes a single sentence. Inputs use fixed-length padding and truncation. The updated scripts replace removed datasets.load_metric with explicit accuracy and binary F1, use eval_strategy="epoch", disable external reporting, and save/reload each final model before the practical examples. Replacing the deprecated metric API leaves the metric definitions unchanged.')
 s+=p('The dataset label metadata defines SST-2 as 0 = negative and 1 = positive; the handout reverses these labels in one paragraph. MRPC uses 0 = not equivalent and 1 = equivalent. The report follows the dataset. Accuracy is the fraction of correct labels; binary F1 is 2TP/(2TP + FP + FN), using label 1 as positive. Both metrics are reported for both tasks to cover the differing metric descriptions in the materials.')
 s+=h('2. Validation after each epoch')
 rows=[]
 for t in ['mrpc','sst2']:
  seen=set()
  for r in met[t]['history']:
   if 'eval_accuracy'in r and r['epoch'] not in seen:
    seen.add(r['epoch']);rows.append([t.upper(),int(r['epoch']),f"{r['eval_loss']:.5f}",f"{100*r['eval_accuracy']:.2f}%",f"{r['eval_f1']:.5f}"])
 s+=table(['Task','Epoch','Validation loss','Accuracy','F1'],rows)
 s+=p('The requested final epoch yields MRPC accuracy 70.34% and F1 0.81805; SST-2 accuracy 84.17% and F1 0.84768. These are validation results, not test-set estimates. Final models are saved locally, and full validation predictions accompany the run evidence. The small MRPC training set provides fewer task-specific examples than SST-2; accuracy and F1 also respond differently to class balance, so the higher MRPC F1 should not be read as a cross-task performance ranking.')
 for t in ['mrpc','sst2']:
  cm=np.array(met[t]['confusion_matrix']);s+=h3(t.upper()+' confusion matrix')+table(['True \\ predicted','0','1'],[[i,*cm[i].tolist()] for i in range(2)])
 s+='<div class="page"></div>'+h('3. Five practical examples per task')+p('These are the exact training examples selected by the teacher scripts: MRPC indices 25–29 and SST-2 indices 0–4. They demonstrate the saved model’s inference path. They are not independent evaluation cases; the validation tables above provide that evidence.')
 comments={
 'mrpc':[
 'The two sentences preserve the same stated intention about beautiful people and a building; attribution details do not change the core proposition.',
 'The sentences share index levels and numbers but describe different market movements and time references. Correctly separating them requires more than lexical overlap.',
 'The first sentence describes a future return to Earth; the second describes current residence on the space station. Shared astronaut names lead to a positive prediction despite the difference in propositions.',
 'Both describe Singapore as the twelfth-largest US trading partner with roughly the same trade volume; the supplied annotation treats them as paraphrases.',
 'The two formulations report increases in the same set of economic sub-indices, preserving the main meaning.'
 ],
 'sst2':[
 'The fragment has an unusual, unfavorable wording; the prediction matches the provided negative label.',
 '“No wit” and “labored gags” are direct negative assessments, and the predicted label agrees.',
 '“Loves its characters” and “rather beautiful” supply positive evaluative cues, correctly classified as positive.',
 'The phrase includes the positive-looking word “satisfied”, but the gold label treats remaining the same as criticism. The positive prediction misses that evaluative context.',
 '“Worst” and “clichés” strongly indicate criticism and the model predicts the negative label.'
 ]}
 for t in ['mrpc','sst2']:
  s+=h3(t.upper())
  for i,r in enumerate(met[t]['examples']):
   s+='<section class="pair">'+p('<b>Training index '+str(r['train_index'])+'</b>')
   for j,text in enumerate(r['texts']):s+=p(('Sentence '+str(j+1)+': ' if len(r['texts'])>1 else '')+e(text))
   s+=p(f"Gold {r['label']}; prediction {r['prediction']}; {'correct' if r['correct'] else 'incorrect'}. "+comments[t][i])+'</section>'
 s+=h('4. Interpretation and sources')+p('The two completed fine-tuning runs demonstrate pretrained transfer for sentence and sentence-pair classification. Inspecting errors reveals the importance of proposition-level differences in MRPC and context-sensitive sentiment in SST-2. The practical examples are useful behavioral checks, while the final validation scores summarize held-out performance.')
 s+=p('Teacher sources: Bert_how_to_run.pdf pp. 1–2; NPL Project 4 tasks.pdf pp. 6–9; mrpc.py and sst2.py. Model and dataset sources: <a href="https://huggingface.co/prajjwal1/bert-mini">BERT-mini model card</a>; <a href="https://huggingface.co/datasets/nyu-mll/glue">GLUE dataset card</a>. The model card credits the compact BERT work by Turc et al. and the converted checkpoint by Bhargava et al. Local checkpoints remain available; the teacher materials do not specify uploading model weights.')
 s+=log_appendix(list(runs.values()));doc('Project 4: BERT on MRPC and SST-2',s,'Project4_Report.html')

if __name__=='__main__':
 if len(sys.argv)>1 and sys.argv[1]=='logs':prepare_logs()
 else:word_reports();transformer_report();bert_report()
