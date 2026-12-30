"""Reproduce the study map and within-case contrasts from the supplied UTF-8 CSV inputs.
Python 3.11+, matplotlib, numpy. Run from any directory. No network is needed.
Classification is an input, not an output of title matching. Units in costs.csv
are annual USD as reported for discrete solutions in Blankson and Lala (2026)."""
from pathlib import Path
import csv, re, collections
import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
base=Path(__file__).resolve().parent
figdir=base.parent/'Figures'
figdir.mkdir(exist_ok=True)
def read(name):
 with (base/name).open(encoding='utf-8-sig') as f:return list(csv.DictReader(f))
rows=read('records.csv')
assert len(rows)==len({r['doi'].lower().strip() for r in rows})==len({r['id'] for r in rows})==167
decisions=['Design','Operation','Control','Estimation','Power flow']
assert set(r['decision'] for r in rows)==set(decisions)
patterns={'Mobility':r'\b(?:evs?|pevs?|phevs?|electric vehicles?|vehicle to grid|v2g)\b',
'Microgrid':r'\b(?:microgrids?|micro grids?)\b',
'Hydrogen or fuel cell':r'\b(?:hydrogen|fuel cells?|pemfcs?)\b',
'Photovoltaics':r'\b(?:photovoltaics?|pv|mppt|solar cells?)\b',
'Storage':r'\b(?:batter(?:y|ies)|storage|bess|ess)\b'}
def tags(r):
 s=re.sub('[^a-z0-9]+',' ',r['title'].lower())
 return [int(re.search(p,s)!=None) for p in patterns.values()]
mapped=[r for r in rows if r['use']=='Map']
def counts(a):return [sum(r['decision']==d for r in a) for d in decisions]
def matrix(a):return np.array([counts([r for r in a if tags(r)[i]]) for i in range(len(patterns))])
def report(a):
 print(len(a),counts(a),collections.Counter(r['year'] for r in a),collections.Counter(r['publisher'] for r in a))
 print(matrix(a),matrix(a).sum(axis=1),collections.Counter(sum(tags(r)) for r in a))
for a in [mapped,rows,[r for r in mapped if r['raw_label'] not in ('NR','Multiple')],[r for r in mapped if r['publisher']!='Elsevier'],[r for r in mapped if r['role']=='Case']]:report(a)
with (base/'title_signals.csv').open('w',encoding='utf-8',newline='') as f:
 w=csv.writer(f);w.writerow(['id']+list(patterns));w.writerows([[r['id']]+tags(r) for r in rows])
print('Year × decision', [counts([r for r in mapped if r['year']==str(y)]) for y in range(2022,2027)])
for i in (0,2,3):
 print(list(patterns)[i],[(r['id'],r['decision']) for r in mapped if tags(r)[i]])
alt=[dict(r,decision='Operation') if r['mixed']=='1' else r for r in mapped]
print('All mixed in operation',counts(alt))
print('First 11 plus four extensions',counts([r for r in mapped if r['role']!='Index']))
print('Without secondary matches',counts([r for r in mapped if r['id'] not in ('F017','F047','F050','F129')]))
for i in (0,2,3):print('Alternative',list(patterns)[i],matrix(alt)[i])
costs=read('costs.csv')
h=np.array([float(x['Harris_Hawks_USD_year']) for x in costs])
c=np.array([float(x['CDO_USD_year']) for x in costs])
print('CDO minus Harris Hawks, USD/year',c-h,'Percent',100*(c/h-1))
info=np.array([float(x['INFO_USD_year']) for x in costs])
ranked=np.sort(np.vstack([c,h,info]),axis=0)
best=ranked[0]
assert np.array_equal(best,np.minimum(c,h))
running=np.minimum.accumulate(best)
print('Third method INFO (USD/year)',info)
print('Cheapest in row, gap to second, running minimum, excess, change vs strictest',best,ranked[1]-best,running,best-running,best-best[0])
nd,no=counts(mapped)[:2]
nm=sum(int(r['mixed']) for r in mapped)
assert all(r['decision']=='Design' for r in mapped if r['mixed']=='1')
first=next((k for k in range(nm+1) if no+k>nd-k),None)
print('First reassignment with operation larger', first)
print('Design or operation',nd+no,(nd+no)/len(mapped))
print('Relative excess vs. strict design, %',100*(best/best[0]-1))
print('Active cases by evidence source',collections.Counter(r['material'] for r in read('cases.csv')))
assert {r['id'] for r in read('cases.csv')}=={r['id'] for r in mapped if r['role'] in ('Case','Extension')}
for row in read('comparisons.csv'):
 lo,hi=float(row['before']),float(row['after'])
 print(row['id'],row['metric'],'compared minus reference',round(hi-lo,5),row['unit'],round(100*(hi/lo-1),4),'%')
mpl.rcParams.update({'font.size':9,'font.family':'DejaVu Sans','axes.spines.top':False,'axes.spines.right':False,'axes.labelcolor':'#17324a','axes.edgecolor':'#8295a3','axes.linewidth':0.7,'text.color':'#17324a','xtick.color':'#17324a','ytick.color':'#17324a','pdf.fonttype':42})
navy='#174565';teal='#00796e';ochre='#b55021'
def save(fig,n):
 n=['A1','A2','A3','1','2','3'][n-1]
 for ext in ['png','pdf']:fig.savefig(figdir/f'Fig{n}.{ext}',dpi=600,bbox_inches='tight',pad_inches=.08,facecolor='white')
 plt.close(fig)
fig,ax=plt.subplots(figsize=(6.44,3.1))
A=np.array([counts([r for r in mapped if r['year']==str(y)])for y in range(2022,2027)]).T
start=np.zeros(5)
for j,col in enumerate([navy,teal,'#77b9ba','#e7ae64','#875378']):
 ax.barh(range(5),A[j],left=start,height=.62,color=col,label=decisions[j])
 for y,val in enumerate(A[j]):
  if val:ax.text(start[y]+val/2,y,str(val),ha='center',va='center',color='white' if j in [0,1,4] else '#0e293b',fontsize=8)
 start+=A[j]
for y,t in enumerate(start):ax.text(t+.7,y,str(int(t)),va='center',weight='bold')
ax.invert_yaxis();ax.set_yticks(range(5),range(2022,2027));ax.set_xlim(0,56);ax.set_xlabel('Mapped articles by issue year');ax.spines['left'].set_visible(False);ax.tick_params(axis='y',length=0);ax.legend(ncol=5,loc='lower center',bbox_to_anchor=(.5,1.0),frameon=False,fontsize=8,handlelength=1.2,columnspacing=1.35)
save(fig,1)
fig,ax=plt.subplots(figsize=(5.15,2.8))
z=matrix(mapped);shares=z/z.sum(axis=1,keepdims=True)
cm=mpl.colors.LinearSegmentedColormap.from_list('blue',['#f4f7fa','#a6d7d4','#367f94','#123857'])
im=ax.imshow(shares,cmap=cm,aspect='auto',vmin=0,vmax=.63)
for i,j in np.ndindex(z.shape):
 ax.text(j,i,str(z[i,j]),ha='center',va='center',fontsize=10,weight='bold',color='white' if shares[i,j]>.365 else '#16293d')
ax.set_yticks(range(5),[s+'  ('+str(int(n))+')' for s,n in zip(patterns,z.sum(axis=1))],fontsize=8.5)
ax.set_xticks(range(5),decisions,fontsize=8);ax.xaxis.tick_top();ax.tick_params(length=0,pad=6)
for sp in ax.spines.values():sp.set_visible(False)
for v in np.arange(.5,4.51):ax.axhline(v,color='white');ax.axvline(v,color='white')
cb=fig.colorbar(im,ax=ax,orientation='horizontal',pad=.09,fraction=.065,aspect=45,ticks=[0,.15,.3,.45,.6],format=mpl.ticker.PercentFormatter(1,0));cb.set_label('Share of articles within each title group',fontsize=8.5)
save(fig,2)
fig,ax=plt.subplots(figsize=(6.4,3.16));x=np.arange(nm+1)
ax.plot(x,nd-x,'o-',lw=1.65,ms=4.2,color=navy,label='Design')
ax.plot(x,no+x,'s--',lw=1.65,ms=4,color=ochre,label='Operation')
cross=(nd-no)/2
ax.axvline(cross,ls=':',lw=1.1,color='#64758c')
ax.text(cross+.35,nd+.7,f'Order reverses at {first}',fontsize=8.6,va='top')
for i,j,col in [(0,nd,navy),(0,no,ochre),(nm,nd-nm,navy),(nm,no+nm,ochre)]:ax.text(i+(-.4 if i==0 else .4),j,str(j),ha='right' if i==0 else 'left',va='center',color=col,weight='bold')
ax.set_xlim(-1.6,18.6);ax.set_ylim(43.7,67);ax.set_xticks([0,2,4,6,8,10,12,14,16,17]);ax.set_ylabel('Mapped articles');ax.set_xlabel('Mixed studies assigned to operation instead of design');ax.legend(loc='lower center',bbox_to_anchor=(.5,1.0),frameon=False,ncol=2);ax.set_axisbelow(True);ax.grid(axis='y',color='#e3e9ee',lw=.7);save(fig,3)
fig,ax=plt.subplots(figsize=(6.4,2.66))
for y,(aa,bb) in enumerate(zip(h,c)):
 ax.plot([aa,bb],[y,y],color='#b9c9d3',lw=2,zorder=1)
 for v,col,mark,lab in [(aa,navy,'o','Harris Hawks'),(bb,ochre,'s','Chaos-driven optimization')]:
  ax.scatter(v,y,s=46,color=col,marker=mark,zorder=3,label=lab if y==0 else None)
  ax.text(v,y-.145,f'{v:,.0f}',ha='center',va='bottom',fontsize=8.5,color=col,weight='bold')
ax.set_yticks([0,1,2],['0%','0.5%','1%']);ax.set_ylabel('Allowed LPSP');ax.set_ylim(2.45,-.65);ax.set_xlabel('Reported annualized cost of the discrete design (USD/year)');ax.set_xlim(8000,19200);ax.set_xticks(np.arange(8000,19000,2000));ax.xaxis.set_major_formatter(mpl.ticker.StrMethodFormatter('{x:,.0f}'));ax.legend(loc='lower center',bbox_to_anchor=(.5,1.0),ncol=2,frameon=False);ax.grid(axis='x',lw=.65,color='#e3e9ee');ax.set_axisbelow(True);save(fig,4)

# Targeted search and within-study reanalysis
import itertools
def group(rows,keys):
 out=collections.defaultdict(list)
 for row in rows:out[tuple(row[k] for k in keys)].append(row)
 return out
def save_csv(name,header,arr):
 with (base/name).open('w',encoding='utf-8',newline='') as f:
  w=csv.writer(f);w.writerow(header.split());w.writerows(arr)
screen=read('screening.csv')
ids={r['record'] for r in screen if r['status']=='Include'}
assert len(screen)==60 and len({r['first_record'] for r in screen})==42
assert all(sorted(int(r['rank']) for r in g)==list(range(1,11)) for g in group(screen,['query']).values())
print('Targeted search',collections.Counter(r['status'] for r in screen))
lr=read('limits.csv')
assert {r['record'] for r in lr}==ids
assert len(lr)==len({(r['record'],r['system'],r['metric'],r['method'],r['cap_percent']) for r in lr})==139
annual=[r for r in lr if r['unit']=='USD/year']
for r in annual:
 if r['record']=='R26':
  assert float(r['cost'])=={'Harris Hawks':h,'CDO':c,'INFO':info}[r['method']][[0,.5,1].index(float(r['cap_percent']))]
series=group(annual,['record','system','method'])
def steps(series,measure='cost'):
 out=[]
 for key,group_ in series.items():
  vals=sorted((float(z['cap_percent']),float(z[measure]))for z in group_)
  for (l,a),(k,b) in zip(vals,vals[1:]):out.append([*key,l,k,a,b,b-a,100*(b/a-1)])
 return out
adj=steps(series)
save_csv('annual_changes.csv','record system method from_cap to_cap first_USD_year second_USD_year change_USD_year change_percent',adj)
def signs(rows):return [int(sum(np.sign(row[-2])==x for row in rows)) for x in [-1,0,1]]
print('Annual cost series, rows, steps, fall/tie/rise',len(series),len(annual),len(adj),signs(adj))
for drop in ['R09','R18','R26','R32']:
 print('Without',drop, signs([a for a in adj if a[0]!=drop]))
pooled=[]
for key,data in group(annual,['record','system']).items():
 least=np.inf
 for (cap,),rr in sorted(group(data,['cap_percent']).items(),key=lambda item:float(item[0][0])):
  values=np.array([float(x['cost']) for x in rr])
  least=min(least,values.min())
  pooled.append([*key,cap,len(rr),values.min(),values.max(),values.max()-values.min(),least,values.min()-least])
print('Setting rows, first settings, subsequent settings, positive excess',len(pooled),len(group(annual,['record','system'])),len(pooled)-len(group(annual,['record','system'])),sum(row[-1]>0 for row in pooled))
print('Change in endpoint unit costs, R03',steps(group([r for r in lr if r['record']=='R03'],['record','method','metric'])))
save_csv('comparators.csv','record system cap_percent n_methods local_low local_high range lowest_so_far excess_USD_year',pooled)
npcs=steps(group([r for r in lr if r['metric']=='Net present cost'],['record','method','system']))
print('F041 net present cost exception',[e for e in npcs if e[-2]>0])
print('R19 changes',steps(group([r for r in lr if r['record']=='R19'],['record','method','metric'])))
ee=read('energy.csv')
g=group([r for r in ee if r['group']=='Common'],['inputs'])
assert len(g)==6
for (case,),a in g.items():
 assert [float(t['cap_percent']) for t in a]==[0,1,2,3,4]
 assert all(float(x['realized_loss_percent'])<=float(x['cap_percent']) for x in a)
 assert [float(x['annual_USD']) for x in a]==[float(row['cost'])for row in annual if row['record']=='R32' and row['system']==case]
for key in ['annual_USD','emissions_kg_year','renewable_percent']:
 s=steps(g,key);print('F056',key,signs(s))

print('R32 observed annual saving, increase in reported emissions, decline in renewable percentage points')
for k,a in g.items():
 pct=lambda key:100*(float(a[-1][key])/float(a[0][key])-1)
 print(k[0],round(-pct('annual_USD'),3),round(pct('emissions_kg_year'),3),round(100-float(a[-1]['renewable_percent']),3))
runs=[]
for r in read('replications.csv'):
 n=int(r['n']);mi,ma,ss,hi,ha,sh=map(float,[r[k] for k in ['coati_min','coati_mean','coati_sd','hippo_min','hippo_mean','hippo_sd']])
 runs.append([r['system'],mi-hi,ma-ha,abs(ss-sh)/n**.5,((ss**2+sh**2)/n)**.5,(ss+sh)/n**.5])
print('R09 minimum and mean gaps and possible standard errors for correlations 1, 0, -1',runs)
save_csv('run_contrasts.csv','system minimum_gap mean_gap se_positive_one se_zero se_negative_one',runs)
# Figure 5. Normalize each input case to its own zero-loss design.
# Using two scales avoids attributing the same size to cost and emissions changes.
fig,ax=plt.subplots(1,2,figsize=(7.8,3.42),gridspec_kw={'wspace':.125})
for n,key in enumerate(['annual_USD','emissions_kg_year']):
 z=np.array([[float(r[key]) for r in a] for a in g.values()])
 z=100*(z[:,1:]/z[:,:1]-1)
 mag=(-1 if n==0 else 1)*z
 mx=33 if n==0 else 360
 cm=mpl.colors.LinearSegmentedColormap.from_list('cost' if n==0 else 'emissions', ['#f4f7fa','#8fc9c6','#0e4961'] if n==0 else ['#fff7ec','#f1ac68','#8b3516'])
 a=ax[n]
 a.imshow(mag,cmap=cm,vmin=0,vmax=mx,aspect='auto')
 for (i,j),v in np.ndenumerate(z):
  a.text(j,i,format(v,'+.1f').replace('-','−')+'%',ha='center',va='center',fontsize=8.8,weight='bold',color='white' if abs(v)>.69*mx else '#132735')
 a.set_xticks(range(4),['1%','2%','3%','4%']);a.xaxis.tick_top()
 a.set_yticks(range(6),[k[0]for k in g] if n==0 else ['']*6)
 a.tick_params(length=0,pad=5);a.set_title(['(a) Annual cost','(b) Annual emissions'][n],fontsize=10.7,weight='bold',pad=10)
 for sp in a.spines.values():sp.set_visible(False)
 for i in range(1,6):a.axhline(i-.5,color='white',lw=1.5)
 for j in range(1,4):a.axvline(j-.5,color='white',lw=1.5)
fig.text(.505,.005,'Change from each input case at a 0% loss limit',ha='center',color=navy,fontsize=9.8)
save(fig,5)

# All rows in this section are within published studies, at their reported precision.
def prices(rr):return min(float(x['annual_USD']) for x in rr) if rr else None
def choice(rr):
 val=prices(rr)
 return ' | '.join(r['method']+'@'+r['cap_percent'] for r in rr if float(r['annual_USD'])==val) or 'none'
def eligible(rr,cap,floor):
 return [r for r in rr if float(r['loss_percent'])<=cap and float(r['renewable_percent'])>=floor]
a=read('alternatives.csv')
out=[]
for (name,),rr in group(a,['inputs']).items():
 assert len(rr)==6
 current=[r for r in rr if r['origin']=='Table 3']
 assert len(current)==4
 for r in rr:
  if r['method']=='H-HS-SA':
   expected=next(u for u in ee if u['inputs']==name and u['cap_percent']==r['cap_percent'])
   for k in ('annual_USD','renewable_percent','emissions_kg_year','loss_percent'):
    assert float(r[k])==float(expected['realized_'+k if k=='loss_percent' else k])
 for floor in (0,80,85,90,95,100):
  local,allset=eligible(current,2,floor),eligible(rr,2,floor)
  if floor in (0,85,90,95,100):assert prices([r for r in allset if r["method"]!="PSO"])==prices(allset)
  added=prices(allset)-prices(current)
  out.append([name,floor,len(local),choice(local),prices(local),choice(allset),prices(allset),added,100*added/prices(current)])
save_csv('floor_results.csv','inputs floor_percent n_current current_methods current_USD_year all_methods all_USD_year increment_USD_year increment_percent',out)
for f in [0,80,85,90,95,100]:
 t=[x for x in out if x[1]==f]
 print('Renewable floor, empty sets at 2%, extra costs incl. stricter alternatives',f,sum(x[2]==0 for x in t),[x[-2] for x in t])
 if f==90:print(t)
# The cost screen is a conditional re-selection. It performs no optimization.
p=read('achieved.csv');rr=[]
for (name,),dd in group(p,['system']).items():
 for cap in (0,.85,.90,.95,1):
  ok=eligible(dd,cap,0)
  rr.append([name,cap,len(ok),choice(ok),prices(ok),prices(ok)-prices(dd)])
save_csv('loss_results.csv','system allowed_loss_percent n_eligible lowest_candidates cost_USD_year increment_vs_1_percent',rr)
print('Achieved loss, sensitivity to 0.9% ceiling',[e for e in rr if e[1]==.9])
# A necessary condition for a set of n observations with maximum M and mean m
# is population SD >= (M-m)/sqrt(n-1). The sample SD is at least that large.
# For whole-dollar entries, reduce M by 0.5 and raise m and SD by 0.5.
bounds=[]
for r in read('run_checks.csv'):
 n,b,w,m,s,t=[float(r[x])for x in ('n','best','worst','mean','sd','table3_cost')]
 low=max(w-m-1,0)/(n-1)**.5
 bounds.append([r['inputs'],r['method'],low,s+.5,'review' if low>s+.5 else 'passes bound',t-b])
save_csv('dispersion_bounds.csv','inputs method minimum_population_SD maximum_printed_SD result table3_minus_table2',bounds)
print('Values requiring SD reconciliation',[r for r in bounds if r[4]=='review'])
print('Best cost differences between source tables',[r for r in bounds if r[5]])
print('Gharib and Mohammadbeigi, NPC drop (%)',100*(1-float(read('diesel.csv')[-1]['NPC_USD'])/float(read('diesel.csv')[0]['NPC_USD'])))
print('R15 by outcome',[(p,signs(steps(group([r for r in lr if r['record']=='R15' and r['metric']==p],['method']))))for p in ('Life-cycle cost','Unit cost')])
print('F101 rounding range (%)',100*(1-2.795/3.135),100*(1-2.785/3.145))
print('Annual thresholds with achieved values (Gupta and Wong)', signs([r for r in adj if r[0] in ['R09','R32']]))
print('Drop R18 and R32',signs([r for r in adj if r[0] not in ['R18','R32']]))
print('Drop R26, R18 and R32',signs([r for r in adj if r[0] not in ['R26','R18','R32']]))
# Fractional counting sensitivity for the 17 records with mixed tasks.
print('Equal shares of mixed records. Design, operation',nd-nm/2,no+nm/2)
assert signs(adj)==[46,1,1] and len(group(annual,['record']))==4 and len(g)==6
assert all(float(r['loss_percent'])<=float(r['cap_percent'])for r in read('diesel.csv')+p)
fig,ax=plt.subplots(figsize=(6.8,3.22))
for j,(floor,color,mk,dx) in enumerate([(85,'#347e80','o',-.2),(90,navy,'s',0),(95,ochre,'^',.2)]):
 x=[a[-2] for a in out if a[1]==floor]
 y=np.arange(len(x))+dx
 for k,v in enumerate(x):ax.plot([0,v],[y[k]]*2,color=color,alpha=.48,lw=1.1)
 ax.scatter(x,y,s=33,c=color,marker=mk,label=f'{floor}% minimum',zorder=5)
ax.set_yticks(range(6),[t[0]for t in out if t[1]==90]);ax.invert_yaxis()
ax.set_xlim(-320,11500);ax.set_xticks(np.arange(0,10001,2000));ax.xaxis.set_major_formatter(mpl.ticker.StrMethodFormatter('{x:,.0f}'))
ax.set_axisbelow(True);ax.grid(axis='x',lw=.55,color='#d6dfe4')
ax.legend(loc='lower center',bbox_to_anchor=(.48,1.0),ncol=3,fontsize=8.5,frameon=False)
ax.set_xlabel('Additional annual cost at a 2% supply loss limit (USD/year)')
save(fig,6)
# Normalize to the cost of supplying the full demand in the same input case (R32, Eq. 15).
delivery=[]
for (name,),arr in g.items():
 c0=float(arr[0]['annual_USD']); assert float(arr[0]['realized_loss_percent'])==0
 for t in arr:
  frac=float(t['realized_loss_percent'])/100
  r=float(t['annual_USD'])/c0
  delivery.append([name,int(t['cap_percent']),frac*100,c0,float(t['annual_USD']),100*(1-r),100*(1-r/(1-frac)),(1-r)/frac if frac>0 else None])
save_csv('delivery.csv','inputs limit_pct loss_pct baseline_USD cost_USD saving_pct served_saving_pct break_even_multiple',delivery)
assert all(x[6]<y[6] for x,y in zip(delivery,delivery[1:]) if x[0]==y[0])
print('R32 endpoint savings per delivered energy and threshold multiple',[(t[0],round(t[6],3),round(t[7],3))for t in delivery if t[1]==4])

# Discrete costs independently transcribed from the primary article's Table 22.
disc=read('discrete.csv')
for i,row in enumerate(costs):
 for method,field in [('CDO','CDO_USD_year'),('HHO','Harris_Hawks_USD_year'),('INFO','INFO_USD_year')]:
  t=disc[3*i+['CDO','HHO','INFO'].index(method)]
  assert t['method']==method and float(t['cap_percent'])==float(row['LPSP_percent'])
  assert float(row[field])==float(t['discrete_USD'])
print('CDO minus HHO at zero, continuous and discrete', [round(float(disc[0][k])-float(disc[1][k]),4) for k in ['continuous_USD','discrete_USD']])
print('R26 conflicting storage counts at 1 percent',[(r['method'],r['HS_table'],r['HS_text_at_1_if_different']) for r in disc if r['HS_text_at_1_if_different']])
# Second search and integrated analysis. Input fields are documented in README.txt.
from statistics import median
from math import isclose, sqrt
from itertools import combinations
extra=read('update_screening.csv')
allhits=screen+extra
first={r['record']:r for r in allhits if r['record']==r['first_record']}
assert len(allhits)==140 and len(first)==87
assert all(r['first_record'] in first and r['reason'] for r in allhits)
assert all(sorted(int(r['rank']) for r in rr)==list(range(1,11)) for rr in group(allhits,['query']).values())
print('Update status',collections.Counter(r['status']for r in extra))
assert len({r['query']for r in allhits})==14
sel={i for i,r in first.items() if r['status']=='Include'}
assert len(sel)==16
screened={r['id']:r for r in read('fixed_decisions.csv')}
pat=r'reliab|lpsp|loss of (power|load)|unmet'
hits=[r['id']for r in rows if re.search(pat,r['title'],re.I)]
assert set(hits)==set(screened)
save_csv('title_audit.csv','id doi title title_signal decision reason',[[r['id'],r['doi'],r['title'],int(r['id'] in hits),screened.get(r['id'],{}).get('decision','No signal'),screened.get(r['id'],{}).get('reason','No title match under the specified rule.')]for r in rows])
print('Fixed index check',hits)
u=read('update_values.csv')
assert len(u)==113
allrows=lr+u
assert {r['record'] for r in allrows}==sel
keys=['record','system','method','metric','unit','cap_percent']
assert len(allrows)==len(group(allrows,keys))==252
h='record system method metric unit loss_level_percent cost locator setting_type note'
save_csv('all_values.csv',h,[[r[k]for k in keys]+[r['cost'],r['locator'],r.get('setting_type','source setting'),r.get('note','See sources.csv')]for r in allrows])
ann=[r for r in allrows if r['unit']=='USD/year']
full=group(ann,['record','system','method'])
changes=steps(full)
assert (len(ann),len(full),len(changes),signs(changes))==(82,23,59,[57,1,1])
save_csv('all_annual_changes.csv','record system method from_cap to_cap first_USD_year second_USD_year change_USD_year change_percent',changes)
ids=sorted({r['record']for r in ann})
summary=[]
for drop in [()]+[(i,)for i in ids]+[('R26','R32'),('R18','R26','R32'),('R09','R32','U25'),('R18','R26','U10')]:
 rem=[r for r in changes if r[0] not in drop]
 summary.append(['+'.join(drop)or'None',len(set(x[0]for x in rem)),len(rem),*signs(rem)])
save_csv('omissions.csv','omitted studies steps lower equal higher',summary)
print('Omissions',summary)
summ=[]
for key,rr in group(ann,['record','system']).items():
 best=float('inf')
 for (cap,),rrr in sorted(group(rr,['cap_percent']).items(),key=lambda x:float(x[0][0])):
  low=min(float(v['cost'])for v in rrr)
  best=min(low,best)
  summ.append([*key,cap,len(rrr),low,best,round(low-best,4)])
assert len(summ)==58 and len(group(ann,['record','system']))==15
assert [(r[0],r[2],r[-1])for r in summ if r[-1]>0]==[('R26','0.5',1558)]
save_csv('all_comparators.csv','record system cap_percent methods local_low_USD carried_low_USD gap_USD',summ)
# Each method and case has one endpoint ratio. Each article then receives one median.
ends=[]
for key,rr in full.items():
 g=sorted(rr,key=lambda a:float(a['cap_percent']))
 a1,a2=g[0],g[-1]
 ends.append([*key,a1['cap_percent'],a2['cap_percent'],float(a1['cost']),float(a2['cost']),100*(float(a2['cost'])/float(a1['cost'])-1)])
save_csv('endpoints.csv','record system method first_cap last_cap first_price last_price change_percent',ends)
for i in ids:
 zz=[v[-1]for v in ends if v[0]==i]
 print(i,'Endpoint median, min, max',median(zz),min(zz),max(zz))
# U25. Generation mix check and comparison of stricter choices.
gen=read('generation.csv')
assert len(gen)==12
for r in gen:
 assert float(r['achieved_loss_percent'])<=float(r['cap_percent'])
 assert isclose(sum(float(r[k])for k in ['PV_share','WT_share','diesel_share']),100,abs_tol=.11)
 assert float(r['annual_USD'])==float(next(v['cost']for v in ann if v['record']=='U25' and v['system']==r['system'] and v['cap_percent']==r['cap_percent']))
 r['renew']=round(float(r['PV_share'])+float(r['WT_share']),4)
genout=[]
gs=group(gen,['system'])
for (sys,),rr in gs.items():
 assert [float(x['cap_percent'])for x in rr]==[0,1,2,5]
 for r,t in zip(rr,rr[1:]):
  assert float(r['annual_USD'])>float(t['annual_USD']) and float(r['fuel_L_year'])<float(t['fuel_L_year']) and r['renew']>t['renew']
 print(sys,'Reduction, fuel difference',100*(1-float(rr[-1]['annual_USD'])/float(rr[0]['annual_USD'])),float(rr[-1]['fuel_L_year'])-float(rr[0]['fuel_L_year']))
 for cap in [1,2,5]:
  for floor in [80,85,90,95,100]:
   allowed=[r for r in rr if float(r['cap_percent'])<=cap and r['renew']>=floor and float(r['achieved_loss_percent'])<=cap]
   loc=[r for r in allowed if float(r['cap_percent'])==cap]
   best=min(allowed,key=lambda x:float(x['annual_USD']))if allowed else {}
   genout.append([sys,cap,floor,loc[0]['annual_USD']if loc else '',best.get('cap_percent',''),best.get('annual_USD',''),best.get('renew',''),best.get('fuel_L_year','')])
save_csv('generation_floor.csv','system cap_percent renewable_min_percent local_USD_year winning_cap expanded_USD_year generation_share fuel_L_year',genout)
print('90% floor prices',[r for r in genout if r[2]==90])
# U68 at the same illustrative policy. No inference on the search response.
dd=read('pareto_designs.csv')
sol=[]
for floor in [0,80,85,90,95,100]:
 price=[r for r in dd if float(r['loss_percent'])<=2 and float(r['renewable_percent'])>=floor]
 win=min(price,key=lambda r:float(r['USD_kWh']))if price else {}
 sol.append([floor,len(price),*[win.get(k,'')for k in dd[0]]])
save_csv('pareto_choice.csv','minimum_share n_eligible candidate USD_kWh loss_percent tonnes_CO2_year renewable_percent',sol)
assert [x[2]for x in sol]==['S2','S2','S2','S4','','']
print('U68 cost premium and change in CO2',100*(.173/.167-1),100*(66.2/113.4-1))
# U47 costs of outcomes within a published run, not annual steps.
runpoints=[v for v in u if v['record']=='U47']
moves=steps(group(runpoints,['record','system','method']))
print('U47 decreases/ties/increases',signs(moves))
save_csv('pareto_changes.csv','record run method lower_loss higher_loss first_cost second_cost difference change_percent',moves)
# R32. Strengthen the one-sided bound by requiring BOTH extrema and the mean.
# If n costs include min m and max M, the remaining n-2 have fixed mean.
# Rounding interval arithmetic provides a conservative necessary bound.
extremes=[]
for z in read('run_checks.csv'):
 n=int(z['n']);lo,hi,mu,sd=[float(z[k])for k in ['best','worst','mean','sd']]
 bound=sqrt((max(0,hi-mu-1)**2+max(0,mu-lo-1)**2+max(0,abs(hi+lo-2*mu)-2)**2/(n-2))/n)
 extremes.append([z['inputs'],z['method'],n,lo,hi,mu,sd,bound,sd+.5,'Review' if bound>sd+.5 else 'Pass'])
save_csv('extrema.csv','case method n best worst mean sd conservative_min_population_sd upper_rounded_sd outcome',extremes)
print('Two-sided conflicts',[(r[0],r[1],round(r[7],2))for r in extremes if r[-1]=='Review'])
# Each step counts one local transition, never an independent study.
fig,axs=plt.subplots(1,2,figsize=(6.46,2.72))
for j,(sys,rr) in enumerate(gs.items()):
 label=['PV + wind','PV','Wind'][j]
 color=[teal,navy,ochre][j]
 for k,key in enumerate(['annual_USD','fuel_L_year']):
  axs[k].plot([float(r['cap_percent']) for r in rr],[float(r[key]) for r in rr],color=color,marker=['o','s','^'][j],ms=5,lw=1.55,label=label)
for ax,lab in zip(axs,['(a) Annual cost (USD/year)','(b) Diesel use (L/year)']):
 ax.set_title(lab,fontsize=10,weight='bold',pad=8);ax.set_xticks([0,1,2,5],['0%','1%','2%','5%']);ax.grid(axis='y',color='#E1E8ED',lw=.65);ax.set_axisbelow(True);ax.set_xlabel('Permitted loss',fontsize=9)
 ax.yaxis.set_major_formatter(mpl.ticker.StrMethodFormatter('{x:,.0f}'))
axs[0].set_ylim(2700,7400);axs[1].set_ylim(0,1750)
fig.legend(*axs[0].get_legend_handles_labels(),loc='lower center',bbox_to_anchor=(.53,-.04),ncol=3,frameon=False)
fig.subplots_adjust(wspace=.32,left=.084,bottom=.30,top=.88,right=.982)
for ext in ['png','pdf']:fig.savefig(figdir/f'Fig4.{ext}',dpi=600,bbox_inches='tight',pad_inches=.08,facecolor='white')
plt.close(fig)
# Detail around the decision boundary. Use the values as printed.
detail=[]
for (name,),rr in group(read('alternatives.csv'),['inputs']).items():
 for threshold in [89,89.9,89.99,90,90.01,90.1,91]:
  for methods in ['all','exclude PSO']:
   opts=eligible([v for v in rr if methods=='all' or v['method']!='PSO'],2,threshold)
   here=[v for v in opts if v['origin']=='Table 3']
   detail.append([name,threshold,methods,len(here),prices(here) if here else '',prices(opts),choice(opts)])
save_csv('boundary.csv','inputs floor_percent methods n_local local_cost expanded_cost winners',detail)
for f in [89,89.9,89.99,90,90.01,90.1,91]:
 rr=[r for r in detail if r[1]==f and r[2]=='all']
 print('Floor, no local choices, cheaper earlier design, minima',f,sum(r[3]==0 for r in rr),sum(r[3]>0 and r[4]>r[5] for r in rr),[r[5] for r in rr])
diff_cases=[(aa[0],aa[1],aa[5],bb[5]) for aa,bb in zip(detail[::2],detail[1::2]) if aa[5]!=bb[5]]
print("Changes without PSO",diff_cases)
assert diff_cases==[("Load + all",89,53558,58002)]
# Recompute contrasts from disjoint metric definitions.
assert len([r for r in extremes if r[-1]=='Review'])==6
assert all(r[1]=='PSO' for r in extremes if r[-1]=='Review')
assert len(moves)==30 and signs(moves)==[29,0,1]
assert len([r for r in ends if r[-1]<0])==22
assert sum(v['record']=='U16'for v in u)==48
for uid in ['U16','U33']:
 assert any(r['record']==uid and r['cost']=='222762.8'+('0'if uid=='U16'else'') and r['cap_percent']=='0' for r in u)
print('End of integrated checks')
# Harmonized screening ledger and evidence flow.
cats={'Signal':'Pair not established','Unresolved':'Pair not established','Outside':'Scope'}
dec=collections.Counter(cats.get(r['status'],r['status']) for r in first.values())
assert [dec[k] for k in ['Scope','Pair not established','Relative only','Include']]==[13,57,1,16]
save_csv('joint_screening.csv','record query rank original_title_or_label url first_record original_status harmonized_status reason',[[r['record'],r['query'],r['rank'],r['title'],r['reference_url'],r['first_record'],r['status'],cats.get(r['status'],r['status']),r['reason']] for r in allhits])
from matplotlib.patches import Rectangle
fig,ax=plt.subplots(figsize=(6.7,3.98))
ax.set_xlim(0,10);ax.set_ylim(0,10);ax.axis('off')
def box(x,y,w,h,txt,c,fc):
 ax.add_patch(Rectangle((x-w/2,y-h/2),w,h,fill=True,facecolor=fc,edgecolor=c,lw=.9))
 ax.text(x,y,txt,ha='center',va='center',color=c,fontsize=9.2,linespacing=1.33,weight='bold')
def arr(a,b):
 ax.annotate('',xy=b,xytext=a,arrowprops=dict(arrowstyle='-|>',color='#526b7d',lw=1,shrinkA=1,shrinkB=1))
fg='#163c54';bg='#eff5f9';pale='#ecf7f5'
box(2.7,9,5.16,1.42,'26 ranked searches • 245 results\n60 + 80 + 105 positions',fg,bg)
box(7.86,9,4.1,1.42,'107 repeated positions\n18 + 35 + 54 repeats',fg,bg)
arr((5.28,9),(5.81,9));arr((2.7,8.29),(2.7,7.35))
box(2.7,6.5,5.16,1.7,'138 distinct records\n42 + 45 + 51 new records',fg,bg)
box(7.86,6.5,4.1,2.45,'35 outside scope\n82 without a verified pair\n1 relative change only',fg,bg)
arr((5.28,6.5),(5.81,6.5));arr((2.7,5.65),(2.7,4.48))
box(2.7,3.62,5.16,1.72,'20 publications with prices\n368 monetary entries',teal,pale)
box(7.86,3.62,4.1,1.72,'14 other publications\nNo annual limit series used',fg,bg)
arr((5.28,3.62),(5.81,3.62));arr((2.7,2.76),(2.7,1.81))
box(2.7,.98,5.16,1.66,'6 annual cost studies with limits\n82 prices • 23 series • 59 steps',teal,pale)
box(7.86,.98,4.1,1.66,'57 decreases\n1 tie and 1 increase',teal,pale)
arr((5.28,.98),(5.81,.98))
for ext in ['png','pdf']:fig.savefig(figdir/f'FigS1.{ext}',dpi=600,bbox_inches='tight',pad_inches=.05,facecolor='white')
plt.close(fig)
# Third stage. The full file keeps the setting type and original units explicit.
import statistics as stats
from decimal import Decimal as D
ledger=read('joint_screening.csv')+read('extension_screening.csv')
canonical={r['record']:r for r in ledger if r['first_record']==r['record']}
assert len(ledger)==len(set(r['record']for r in ledger))==245 and len(canonical)==138
assert all(r['first_record'] in canonical for r in ledger)
counts=collections.Counter(r['harmonized_status'] for r in canonical.values())
assert [counts[x] for x in ['Include','Scope','Pair not established','Relative only']]==[20,35,82,1]
print('All searches',len(ledger),len(canonical),counts)
save_csv('integrated_screening.csv',' '.join(ledger[0]),[list(r.values()) for r in ledger])
qrows=[]
for (q,),hits in group(ledger,['query']).items():
 assert sorted([int(r['rank']) for r in hits])==list(range(1,len(hits)+1))
 qrows.append([q,len(hits),sum(r['record'] in canonical for r in hits),sum(r['harmonized_status']=='Include' for r in hits)])
assert len(qrows)==26
save_csv('query_yield.csv','query results new_records new_price_sources',qrows)
points=read('objectives.csv')
dj=read('djelfa.csv')
pump=read('pumping.csv')
assert len(points)==24 and len(dj)==80 and len(pump)==6
v=[]
for r in dj:
 v.append(['V36','Djelfa',r['method'],'COE','USD/kWh',r['LPSP_percent'],r['COE_USD_kWh'],'Table '+r['table']+' #'+r['solution'],'achieved LPSP','RE = '+r['RE_percent']+'%'])
for r in points:
 v.append([r['record'],r['system']+' '+r['storage'],r['method'],'Annual cost',r['unit'],r['loss_percent'],r['cost'],'Table '+r['table']+' '+r['candidate'],'achieved '+r['loss_metric'],r['third_metric']+' = '+r['third']])
for r in pump:
 for met,unit in [('COE','USD_kWh'),('LCC','USD')]:
  v.append(['V106',r['system'],'Multi-objective genetic algorithm',met,unit.replace('_','/'),r['limit_percent'],r[met+'_'+unit],'Section 4.3.2, scenario '+r['scenario'],'assigned LPSP limit','Baseline and stated first percentage-point increment'])
iv=[list(r.values())for r in read('all_values.csv')]+v
assert len(iv)==368 and {r[0]for r in iv}=={k for k,r in canonical.items()if r['harmonized_status']=='Include'}
save_csv('integrated_values.csv','record system method metric unit loss_level_percent cost locator setting_type note',iv)
# Exactly matched endpoints. No interpolation and no intermediate levels required.
def frac(f,t):return 100*(1-float(t)/float(f))
pairs=[]
for (k,s,m),g in full.items():
 vals={float(x['cap_percent']):float(x['cost']) for x in g}
 if 0 in vals and 1 in vals:pairs.append([k,s,m,vals[0],vals[1],frac(vals[0],vals[1])])
save_csv('common_fixed.csv','record system method cost0 cost1 saving_percent',pairs)
cm=[]
for (k,s),g in group(read('common_fixed.csv'),['record','system']).items():
 p0=min(float(x['cost0'])for x in g);p1=min(float(x['cost1'])for x in g)
 prior=[float(a['local_low_USD'])for a in read('all_comparators.csv')if a['record']==k and a['system']==s and float(a['cap_percent'])<=1]
 assert min(prior)==p1
 cm.append([k,s,len(g),p0,p1,frac(p0,p1)])
save_csv('common_choices.csv','record system methods cost0 cost1 saving_percent',cm)
def study_med(name):
 return {k:stats.median(float(x['saving_percent'])for x in g)for (k,),g in group(read(name+'.csv'),['record']).items()}
sm=study_med('common_choices');fm=study_med('common_fixed')
assert (len(pairs),len(cm),len(sm))==(19,14,5) and sum(p[-1]>0 for p in pairs)==18 and all(p[-1]>0 for p in cm)
print('Matched 0-1',sm,fm,stats.median(sm.values()),stats.median(fm.values()))
loo=[]
for drop in [(),*((x,)for x in sorted(sm)),('R26','R32')]:
 loo.append(['+'.join(drop)or'None',len(sm)-len(drop),*[stats.median(v for k,v in a.items()if k not in drop) for a in [sm,fm]]])
save_csv('common_omissions.csv','excluded remaining_studies choice_median_percent fixed_median_percent',loo)
print('Matched sensitivity',loo)
# Dominance in two and three dimensions. Strict separation is sufficient under rounding.
def audit(cand,subset):
 ans=[]
 for (paper,tab),g in group(cand,['record','table']).items():
  eps=list(map(D,['0.005']*3 if paper=='V40'else ['0.05','0.0005','0.05']))
  def dim(x):return [D(x[f])for f in ('cost','loss_percent','third')]
  for x in g:
   by=[];cert=[]
   for n in [2,3]:
    a=dim(x)[:n]
    others=[y for y in g if y!=x]
    wins=[];strict=[];possible=[]
    for y in others:
     b=dim(y)[:n]
     if all(t<=z for t,z in zip(b,a)) and b!=a:wins.append(y['candidate'])
     if all(t+h<z-h for t,z,h in zip(b,a,eps)):strict.append(y)
     if all(t-h<=z+h for t,z,h in zip(b,a,eps)):possible.append(y)
    by.append(' / '.join(wins))
    cert.append(int(bool(strict)if wins else not possible))
   ans.append([subset,paper,tab,x['candidate'],*by,*cert])
 return ans
auditrows=audit(points,'All')+audit([r for r in points if r['record']=='V63' and r['method']!='Base case'],'V63 without base')
save_csv('dominance.csv','subset record table candidate dominated_by_cost_loss dominated_by_all_three stable_two stable_three',auditrows)
print('Changed classifications',[(r[1],r[2],r[3])for r in auditrows[:24]if r[4]and not r[5]])
assert sum(bool(r[4])for r in auditrows[:24])==4 and sum(bool(r[4])for r in auditrows[24:])==1
assert all(not r[5] and r[6] and r[7] for r in auditrows)
# Compare minimum price with and without the extra service requirement.
sel3=[]
for (paper,tab),g in group(points,['record','table']).items():
 limits=[(2,None),(5,None),(5,1)]if paper=='V40'else [(.015,None),(.015,25)]
 for loss,third in limits:
  ok=[r for r in g if float(r['loss_percent'])<=loss and (third is None or float(r['third'])<=third)]
  w=min(ok,key=lambda r:float(r['cost']))if ok else {}
  sel3.append([paper,tab,loss,third,len(ok),w.get('candidate'),w.get('cost'),g[0]['unit']])
save_csv('objective_limits.csv','record table loss_ceiling_percent third_ceiling count choice cost unit',sel3)
djout=[]
for label,g in [('All',dj)]+[(k[0],g)for k,g in group(dj,['method']).items()]:
 for limit in [2,27.5,28,30,35,40]:
  for floor in [0,90]:
   ok=[r for r in g if float(r['LPSP_percent'])<=limit and float(r['RE_percent'])>=floor]
   price=min((float(x['COE_USD_kWh'])for x in ok),default=None)
   best=[r['method']+' #'+r['solution']for r in ok if float(r['COE_USD_kWh'])==price]
   djout.append([label,limit,floor,len(ok),price,' / '.join(best)])
save_csv('djelfa_limits.csv','method loss_ceiling RE_min qualifying min_USD_kWh choices',djout)
for r in djout[:12]:print('Djelfa',r)
pout=[]
for (nm,),g in group(pump,['system']).items():
 a,b=sorted(g,key=lambda r:float(r['limit_percent']))
 pout.append([nm,a['LCC_USD'],b['LCC_USD'],frac(a['LCC_USD'],b['LCC_USD']),frac(a['COE_USD_kWh'],b['COE_USD_kWh'])])
save_csv('pumping_savings.csv','storage LCC0 LCC1 LCC_saving_percent COE_saving_percent',pout)
print('Pumping',pout)
# External contrast is never appended to any main economic input.
fuel=[]
for rec,nm in [('U25','generation.csv'),('V13','external_2021.csv')]:
 for (s,),g in group(read(nm),['system']).items():
  x={int(a['cap_percent']):a for a in g}
  if rec=='V13':assert all(float(r['REP_percent'])>=float(r['REP_min'])==95 for r in g)
  assert all(float(r['achieved_loss_percent'])<=float(r['cap_percent']) for r in g)
  for i,j in list(zip(sorted(x),sorted(x)[1:]))+[(0,5)]:
   fuel.append([rec,s,i,j,'endpoint' if (i,j)==(0,5) else 'adjacent',*[D(x[j][f])-D(x[i][f])for f in ['annual_USD','fuel_L_year']]])
save_csv('fuel_changes.csv','record system cap_from cap_to comparison change_annual_USD change_L_year',fuel)
assert all(r[-2]<0 for r in fuel) and sum(r[0]=='V13' and r[4]=='adjacent' and r[-1]<0 for r in fuel)==10
assert all((r[-1]>0)==(r[0]=='U25') for r in fuel if r[2]==0)
print('Fuel at 0 to 1',[(r[0],r[1],str(r[-1])) for r in fuel if r[2:4]==[0,1]])
# Extra emissions cost supporting a given selection under a fixed service ceiling.
import itertools
from fractions import Fraction as F
out_switch=[]
for cap in ('0.020','0.015'):
 g=[x for x in points if x['record']=='V63'and D(x['loss_percent'])<=D(cap)]
 # A line C + pE may minimize over an interval. Intersect pairwise inequalities for p >= 0.
 for x in g:
  lo=F(0);hi=None
  for y in g:
   if x==y:continue
   gap=(F(y['cost'])-F(x['cost']))*1000
   slope=F(x['third'])-F(y['third'])
   if slope<0:lo=max(lo,gap/slope)
   elif slope>0:hi=gap/slope if hi is None else min(hi,gap/slope)
   elif gap<0:hi=F(-1)
  if hi is None or lo<=hi:
   out_switch.append([cap,x['candidate'],x['cost'],x['third'],float(lo),None if hi is None else float(hi)])
out_switch.sort(key=lambda r:(r[0],r[4]))
assert [r[1] for r in out_switch]==['Balanced A','Balanced B','Emissions-Optimal','Cost-Optimal','Balanced C','Emissions-Optimal']
save_csv('carbon_switches.csv','LOLP1_ceiling_percent candidate cost_thousand_USD_year emissions_source_tons_year min_USD_per_ton max_USD_per_ton',out_switch)
print('Breakpoints',out_switch)
print('All three searches verified. External fuel comparison kept separate.')
# Reconstruct two denominators from the printed generation columns, without re-simulation.
def half_digit(t):return D(5).scaleb(D(t).as_tuple().exponent-1)
check=[]
for r in dj:
 a,b,c,t=[r[k]for k in ['PV_source','WT_source','DG_source','RE_percent']]
 g=D(a)+D(b);f=D(c);dg=half_digit(a)+half_digit(b);df=half_digit(c)
 pub=D(t);h=half_digit(t)
 rf=100*(1-f/g)
 conventional=100*g/(g+f)
 lo=100*(1-(f+df)/(g-dg));hi=100*(1-(f-df)/(g+dg))
 smin=100*(g-dg)/(g-dg+f+df);smax=100*(g+dg)/(g+dg+f-df)
 check.append([r['method'],r['solution'],D(r['LPSP_percent']),D(r['COE_USD_kWh']),pub,rf,conventional,lo,hi,smin,smax,int(pub+h>=lo and pub-h<=hi)])
assert all((x[4]>=90)==(x[5]>=90) for x in check)
print('RF diagnostic: rounding overlap, no overlap, uncertain 90% eligibility under either recomputation',sum(x[-1]for x in check),sum(not x[-1]for x in check),sum(x[7]<=90<=x[8] or x[9]<=90<=x[10] for x in check))
save_csv('generation_check.csv','method solution loss_percent USD_kWh printed_RE reconstructed_RF generation_share RF_low RF_high share_low share_high rounding_overlap',check)
gd=[]
for cap in [28,30]:
 for k,lab in [(4,'printed_RE'),(5,'reconstructed_RF'),(6,'generation_share')]:
  ok=[x for x in check if x[2]<=cap and x[k]>=90]
  gd.append([cap,lab,len(ok),min(x[3]for x in ok)])
assert [r[2]for r in gd]==[19,19,22,19,19,24]
save_csv('generation_sensitivity.csv','loss_ceiling_percent indicator eligible min_USD_kWh',gd)
print('Denominator sensitivity',gd)
# Remove entries outside Eq. (25), keeping the full list for transparent diagnostics.
bound=[(r['method'],r['solution']) for r in dj if not (0<=D(r['PV_kW'])<=80 and 0<=D(r['autonomy_days'])<=3 and 0<=D(r['wind_count'])<=10)]
assert bound==[('MOGOA','1')]
screen25=[]
for cap in [28,30]:
 for k,lab in [(None,'none'),(4,'printed_RE'),(5,'reconstructed_RF'),(6,'generation_share')]:
  ok=[x for x in check if tuple(x[:2]) not in bound and x[2]<=cap and (k is None or x[k]>=90)]
  screen25.append([cap,lab,len(ok),min(x[3]for x in ok)])
assert [r[2]for r in screen25]==[23,18,18,21,49,18,18,23]
assert all(r[3]==s[3] for r,s in zip([r for r in screen25 if r[1]!='none'],gd))
save_csv('bounds_screen.csv','loss_ceiling_percent indicator eligible min_USD_kWh',screen25)
print('With Eq. 25 imposed',screen25)
# Descriptive cross-publication display. Thin segments show the observed range.
nav='#193e56';accent='#007c76';orange='#ad4b19'
fig,ax=plt.subplots(figsize=(6.65,2.84))
ax.spines[['top','right','left']].set_visible(False)
ax.grid(axis='x',lw=.55,color='#dce5e9',zorder=0)
ax.set_axisbelow(True)
ord5=['U10','R09','R26','R32','U25']
labs=['Sarangi et al.','Gupta et al.','Blankson and Lala','Wong et al.','Sharifi et al.']
for i,key in enumerate(ord5):
 vals=[row[-1]for row in cm if row[0]==key]
 ax.plot([min(vals),max(vals)],[i,i],color='#739ba8',lw=1.75,zorder=1)
 dy=[0]*len(vals)
 if len(vals)>1:dy=[.135*((idx%3)-1) for idx in np.argsort(np.argsort(vals))]
 ax.scatter(vals,np.array(dy)+i,s=32,edgecolor='#366783',linewidth=1,facecolor='white',zorder=2)
 ax.scatter([sm[key]],[i],s=41,marker='D',facecolor=accent,edgecolor='white',linewidth=.55,zorder=3)
 ax.text(47,i,f'{sm[key]:.2f}%',ha='left',va='center',color=nav,weight='bold',fontsize=9.4)
ax.text(47,-.63,'Median',ha='left',va='center',weight='bold',color=nav,fontsize=9)
ax.set_xlim(0,54);ax.set_ylim(4.56,-.96)
ax.set_yticks(range(5),[s+'  ('+str(sum(z[0]==key for z in cm))+')' for key,s in zip(ord5,labs)],fontsize=9)
ax.tick_params(axis='y',length=0,pad=5)
ax.set_xticks([0,10,20,30,40]);ax.set_xlabel('Annual saving from the 0% to the 1% limit (%)',fontsize=9.7,labelpad=5)
for ext in ('pdf','png'):fig.savefig(figdir/('Fig5.'+ext),dpi=600,bbox_inches='tight',pad_inches=.07,facecolor='white')
plt.close(fig)
fig,axes=plt.subplots(1,2,figsize=(7.15,3.18),gridspec_kw={'wspace':.40})
for j,ax in enumerate(axes):
 g=[r for r in points if (r['record'],r['table'])==[('V40','9'),('V63','14')][j]]
 ax.grid(lw=.5,color='#dce6eb')
 ax.set_axisbelow(True)
 ax.spines[['top','right']].set_visible(False)
 ax.set_title(['a   Çanakkale, hydrogen','b   Critical loads'][j],loc='left',color=nav,weight='bold',fontsize=10.8,pad=10)
 ax.set_xlabel(['Achieved LPSP (%)','Achieved LOLP₁ (%)'][j],fontsize=9.5)
 ax.set_ylabel('Annual cost (thousand USD)',fontsize=9.2)
 ax.tick_params(labelsize=8.4)
 if not j:ax.set(ylim=(4.15,12.85),xlim=(0,5.65),xticks=range(6),yticks=[5,7,9,11])
 else:ax.set(ylim=(315,430),xlim=(.003,.0218),xticks=[.005,.010,.015,.020],yticks=[325,350,375,400,425])
 for i,r in enumerate(g):
  x=float(r['loss_percent']);y=float(r['cost'])/(1 if j else 1000)
  flagged=i==2;col=orange if flagged else nav
  ax.scatter(x,y,s=55 if flagged else 34,marker='D'if flagged else 'o',fc=col,ec='white',lw=.5,zorder=3)
  offsets=[[(0,-13),(1,8),(-5,9)],[(1,-12),(0,8),(0,9),(-6,-13),(-1,8),(9,7)]][j]
  labels=[['Cost','Loss','Waste'],['Cost','Loss','CO₂','A','B','C']][j]
  ax.annotate(labels[i]+' · '+r['third']+('' if j else '%'),(x,y),xytext=offsets[i],textcoords='offset points',ha=['right','left','right','center','center','center'][i],color=col,fontsize=8.2,weight='bold' if flagged else 'normal')
for ext in ('pdf','png'):fig.savefig(figdir/('Fig6.'+ext),dpi=600,bbox_inches='tight',pad_inches=.08,facecolor='white')
plt.close(fig)
