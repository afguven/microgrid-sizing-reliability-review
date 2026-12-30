"""Plot the outcome on the exact floor intervals, clipped for display at 80 percent."""
from pathlib import Path
import csv
import matplotlib as mpl
mpl.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
from matplotlib.ticker import MultipleLocator
mpl.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'pdf.fonttype':42,'axes.spines.right':False,'axes.spines.top':False,'axes.spines.left':False})
here=Path(__file__).resolve().parent
out=here.parent/'Figures'
out.mkdir(exist_ok=True)
with (here/'share_segments.csv').open()as f: data=list(csv.DictReader(f))
labels={'Actual':'Historical inputs','Load':'Load','Load + solar':'Load + solar','Load + wind':'Load + wind','Load + temperature':'Load + temperature','Load + all':'Load + all forecasts','PV/WT/battery/diesel':'PV + wind','PV/battery/diesel':'PV','WT/battery/diesel':'Wind'}
legend={'same':('Same minimum','#d5e0e7',''),'cheaper':('Lower minimum','#15527a',''),'restored':('Eligibility restored','#2c9384','///'),'neither':('Neither qualifies','#bd6325','')}
fig,ax=plt.subplots(figsize=(8.1,4.85))
fig.subplots_adjust(left=.261,right=.96,bottom=.22,top=.87)
ys=[9,8,7,6,5,4,2.45,1.45,.45]
for r in data:
 a,b=float(r['above_pct']),float(r['through_pct'])
 y=ys[list(labels).index(r['case'])]
 _,color,hatch=legend[r['outcome']]
 ax.barh(y,b-a,left=a,height=.72,color=color,hatch=hatch,edgecolor='white',linewidth=0)
ax.set(xlim=(80,100),ylim=(-.14,9.52))
ax.set_yticks(ys,labels.values())
ax.tick_params(axis='y',length=0,pad=7)
ax.set_xticks([80,82,84,86,88,90,92,94,96,98,100])
ax.set_xlabel('Minimum renewable share (%)',labelpad=7)
ax.axhline(3.23,color='#9ba6b2',lw=.7,xmin=-.31,clip_on=False)
ax.axvline(90,color='#171e23',lw=1.3,ls=(0,(3,2)))
ax.get_xticklabels()[5].set_fontweight('bold')
ax.text(-.34,1.035,'Input cases [10]',ha='left',va='bottom',weight='bold',transform=ax.transAxes)
ax.text(-.34,.31,'Diesel backup [15]',ha='left',va='center',weight='bold',transform=ax.transAxes)
ax.text(90,9.6,'90% reference',ha='center',va='bottom',size=9)
handles=[Patch(facecolor=c,edgecolor='white',hatch=h,label=n) for n,c,h in legend.values()]
fig.legend(handles=handles,loc='lower center',ncol=4,frameon=False,fontsize=9.2,columnspacing=1.25,handlelength=1.5,bbox_to_anchor=(.5,0.0))
for ext in ['png','pdf']:fig.savefig(out/('Fig7.'+ext),dpi=600,bbox_inches='tight',pad_inches=.09)
