"""Regenerate the timing figure from the supplied internal measurements."""
import json
from pathlib import Path
import matplotlib as mpl
mpl.use("Agg")
import matplotlib.pyplot as plt
base=Path(__file__).resolve().parent
data=json.loads((base.parent/"qualification/paths.json").read_bytes())["elapsed"]
plt.rcParams.update({"font.family":"DejaVu Sans","font.size":9,"pdf.fonttype":42,
                     "text.color":"#142f41","axes.labelcolor":"#142f41","xtick.color":"#476171",
                     "ytick.color":"#142f41"})
fig,ax=plt.subplots(figsize=(6.16,2.06))
fig.subplots_adjust(left=.212,right=.983,top=.93,bottom=.25)
ax.set_xlim(-.2,10.1)
ax.set_ylim(-.5,2.55)
ax.set_yticks([2,1,0],["Seeded","Boundary","Favorable"])
ax.set_xticks(range(0,11,2))
ax.grid(axis="x",color="#DAE4EA",linewidth=.5)
ax.set_xlabel("Elapsed seconds for the entire group",labelpad=5)
ax.spines[:].set_visible(False)
ax.tick_params(length=0,pad=5)
for y,name in zip([2,1,0],["seeded","near_boundary","small"]):
    for shift,key,color,marker in ((.14,"direct","#963d20","o"),(-.14,"staged","#006c61","D")):
        t=data[name][key]
        sec=[x/1e9 for x in t["nanoseconds"]]
        ax.plot([min(sec),max(sec)],[y+shift]*2,lw=1.3,color=color,zorder=3)
        ax.scatter(sec,[y+shift]*4,s=15,color="white",edgecolor=color,marker=marker,lw=.9,zorder=4)
        ax.text(max(sec)+.22 if y!=2 or shift<0 else min(sec)-.22,y+shift,
                f'{t["median_seconds"]:.3f}',ha="left" if y!=2 or shift<0 else "right",
                va="center",color=color,fontsize=8.3,fontweight="bold")
fig.savefig(base/"timing.pdf",metadata={"CreationDate":None})
