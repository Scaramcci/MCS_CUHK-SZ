"""Plot the implemented rank assignment; does not consume test results."""
import json
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from protocol import allocation
plt.rcParams.update({'font.size':9,'axes.spines.top':False,'axes.spines.right':False,'pdf.fonttype':42})
fig,axs=plt.subplots(1,4,figsize=(7,1.9),sharey=True,layout='constrained')
records={}
for ax,method in zip(axs,['L-U','L-A','L-M','L-L']):
    a,m=allocation(method,28,9728,31488,8)
    records[method]=dict(attention_ranks=a,mlp_ranks=m,attention_parameters=sum(a)*9728,mlp_parameters=sum(m)*31488)
    ax.step(range(1,29),a,where='mid',label='Attention',color='#245C91')
    ax.step(range(1,29),m,where='mid',label='MLP',color='#D47A24',linestyle='--')
    ax.set_title(method);ax.set_xlabel('Layer');ax.set_xticks([1,14,28]);ax.grid(alpha=.15)
axs[0].set_ylabel('Rank');axs[0].legend(fontsize=7)
Path('report/figures').mkdir(parents=True,exist_ok=True)
fig.savefig('report/figures/allocation.pdf');fig.savefig('report/figures/allocation.png',dpi=200)
Path('results/allocation.json').write_text(json.dumps(records,indent=2)+'\n')
