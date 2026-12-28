"""Rebuild the two vector figures from public counts and the replay module."""
from pathlib import Path
from collections import defaultdict
from fractions import Fraction as F
import csv,sys
import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter
base=Path(__file__).resolve().parent
sys.path.insert(0,str(base.parent/'replay'))
from audit_math import risk_floor,performance
mpl.rcParams.update({'font.size':11,'axes.labelcolor':'#142F41','text.color':'#142F41','xtick.color':'#425E6A','ytick.color':'#425E6A','pdf.fonttype':42})
green='#006C61';navy='#284A68';rust='#963D20';grey='#758991'
def setup():
    fig,ax=plt.subplots(figsize=(7.2,3.1))
    fig.subplots_adjust(left=.101,bottom=.214,right=.818,top=.93)
    for s in ('top','right','left'):ax.spines[s].set_visible(False)
    ax.spines['bottom'].set_color(grey)
    ax.grid(axis='y',color='#dae4e9',lw=.7)
    ax.set_axisbelow(True)
    ax.tick_params(axis='both',length=0,pad=6)
    ax.yaxis.set_major_formatter(PercentFormatter(1,decimals=0))
    return fig,ax
fig,a=setup()
fig.subplots_adjust(right=.957)
a.set(xlim=(0,.35),ylim=(0,.26),xlabel='Proposals that fail before referral')
a.set_xticks([i*.05 for i in range(8)])
a.xaxis.set_major_formatter(PercentFormatter(1,decimals=0))
a.axhline(.05,ls='--',lw=1.3,c=rust)
a.text(.012,.058,'5% risk limit',color=rust,weight='bold')
q=[F(i,2000) for i in range(701)]
a.plot(list(map(float,q)),[float(risk_floor(x)) for x in q],lw=2.4,color=green)
for q,l,h in [(F(110,577),'Missing links   7.96%',.095),(F(63,200),'One citation   20.06%',.218)]:
    a.plot(float(q),float(risk_floor(q)),marker='o',color=navy)
    a.text(float(q)-.004,h,l,ha='right',color=navy,weight='bold')
fig.savefig(base/'floor.pdf',metadata={'CreationDate':None})
with (base.parent/'replay/data/11.10/cases.csv').open() as f:pop=list(csv.DictReader(f))
bydoc=defaultdict(list)
for x in pop:bydoc[x['doc']].append(x)
fig,a=setup()
a.axhline(.2,c=rust,ls='--',lw=1.4)
a.text(.03,.2012,'Workload limit',color=rust,va='bottom')
a.set_xticks([0,.25,.5,.75,1],['0','0.25','0.50','0.75','1'])
a.set_yticks([.15,.16,.17,.18,.19,.20,.21])
a.set(xlim=(-.015,1.015),ylim=(.148,.21),xlabel='Weight given to sampling manuals uniformly')
for key,name,col,offset,mark,style in [('mini','MiniLM',green,.0015,'o','-'),('lexical','TF–IDF',navy,-.0018,'s','-.'),('direct','Direct',rust,0,'D','-')]:
    z0=F(sum(x[key]=='R' for x in pop),len(pop))
    z1=sum(F(sum(x[key]=='R' for x in r),len(r)) for r in bydoc.values())/len(bydoc)
    points=[float(performance(z)['review']) for z in (z0,z1)]
    a.plot([0,1],points,marker=mark,color=col,lw=2,ls=style)
    a.text(1.035,points[1]+offset,name,color=col,va='center',weight='bold')
fig.savefig(base/'mixture.pdf',metadata={'CreationDate':None})
