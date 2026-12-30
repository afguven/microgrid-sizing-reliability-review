"""Recalculate the follow-up comparisons. Use Python 3.9+ with the adjacent Reproduction and Verification directories."""
from pathlib import Path
from decimal import Decimal as D
from statistics import median
from collections import defaultdict,Counter
import csv,itertools
here=Path(__file__).resolve().parent
R=here.parent/'Reproduction'
V=here.parent/'Verification'
def read(name,folder=here):
 with (folder/(name+'.csv')).open(encoding='utf-8-sig') as f:return list(csv.DictReader(f))
def write(name,rows):
 with (here/(name+'.csv')).open('w',newline='',encoding='utf8')as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def by(rows,*cols):
 groups=defaultdict(list)
 for r in rows:groups[tuple(r[c]for c in cols)].append(r)
 return groups
def saving(x,y):return 100*(1-y/x)
obs=[];matches={}
for fname,key,system,method,loss in [('energy','R32','inputs','H-HS-SA','realized_loss_percent'),('generation','U25','system','MPSO','achieved_loss_percent'),('achieved','R09','system',None,'loss_percent')]:
 for r in read(fname,R):
  matches[key,r[system],method or r['method'],D(r['cap_percent'])]=D(r['annual_USD']),D(r[loss])
def add(key,ref,system,m,cap,cost,real,source):
 status='unknown' if real is None else ('within' if real<=cap else 'above')
 obs.append(dict(record=key,ref=ref,system=system,method=m,cap_pct=cap,cost=cost,loss_pct=real,reported_status=status,locator=source))
for r in read('annual_reread',V):
 key,s,m,c,p=r['study'],r['system'],r['method'],D(r['cap_percent']),D(r['original_USD_year'])
 assert p==D(r['reread_USD_year'])
 price,loss=matches.get((key,s,m,c),(p,None));assert price==p
 add(key,r['ref'],s,m,c,p,loss,r['locator'])
assert len(matches)==54==sum(x['loss_pct']!=None for x in obs)
a=read('ethiopia');b=read('table6_pdf_check')
assert len(a)==len(b)==24
for i,(r,v) in enumerate(zip(a,b)):
 assert all(r[k]==v[k] for k in v if k!='row')
 assert int(r['cap_percent'])==[0,1,3,5][i%8//2]
 add('R06','82',r['system'],r['method'],D(r['cap_percent']),D(r['annual_USD']),D(r['loss_percent']),r['locator'])
write('annual_ledger',obs)
print('Prices',Counter(x['reported_status'] for x in obs))
steps=[]
for (k,s,m),a in by(obs,'record','system','method').items():
 rows=sorted(a,key=lambda v:v['cap_pct'])
 for r,v in zip(rows,rows[1:]):
  assert r['cap_pct']<v['cap_pct']
  status={r['reported_status'],v['reported_status']}
  steps.append(dict(record=k,ref=r['ref'],system=s,method=m,cap0=r['cap_pct'],cap1=v['cap_pct'],loss0=r['loss_pct'],loss1=v['loss_pct'],cost0=r['cost'],cost1=v['cost'],saving_pct=saving(r['cost'],v['cost']),screen='fail' if 'above'in status else 'unknown' if 'unknown'in status else 'pass'))
write('expanded_steps',steps)
assert len(steps)==77 and sum(r['saving_pct']>0 for r in steps)==75
assert Counter(r['screen'] for r in steps)=={'pass':51,'unknown':20,'fail':6}
def stat(rows,n):
 papers=by(rows,'record')
 def down(rs):return sum(r['saving_pct']>0 for r in rs)
 return dict(analysis=n,papers=len(papers),steps=len(rows),decreases=down(rows),flat=sum(not r['saving_pct'] for r in rows),increases=sum(r['saving_pct']<0 for r in rows),step_pct=round(100*down(rows)/len(rows),4),paper_balanced_pct=round(100*sum(down(g)/len(g)for g in papers.values())/len(papers),4),positive_median_papers=sum(median(v['saving_pct']for v in g)>0 for g in papers.values()))
summ=[]
for n,sel in [('initial',lambda x:x['record']!='R06'),('all_labels',lambda x:True),('omit_fail',lambda x:x['screen']!='fail'),('both_within',lambda x:x['screen']=='pass'),('no_achieved_pair',lambda x:x['screen']=='unknown'),('omit_1_10_8_82',lambda x:x['record']not in ('R26','R32','R18','R06')),('strict_without_10',lambda x:x['screen']=='pass'and x['record']!='R32')]:
 summ.append(stat([r for r in steps if sel(r)],n))
for (k,),rows in by(steps,'record').items():
 summ.append(stat(rows,k));summ.append(stat([r for r in steps if r['record']!=k],'omit_'+k))
write('influence',summ)
for row in summ:
 print(row['analysis'],row['decreases'],row['steps'],row['paper_balanced_pct'],row['positive_median_papers'])
interval=[]
for rule in ('initial','nominal','within'):
 for (k,s),rows in by(obs,'record','system').items():
  if rule=='initial'and k=='R06':continue
  aa=[[v for v in rows if v['cap_pct']==j and (rule!='within'or v['reported_status']=='within')]for j in [0,1]]
  common=set.intersection(*[set(r['method']for r in g)for g in aa])
  if not common:continue
  u,v=[min(r['cost'] for r in g if r['method']in common)for g in aa]
  interval.append(dict(rule=rule,record=k,system=s,methods=len(common),c0=u,c1=v,saving_pct=saving(u,v),critical_error_pct=(u-v)*100/(u+v)))
write('interval_cases',interval)
for (rule,),g in by(interval,'rule').items():
 ms=[median(y['saving_pct']for y in rows)for rows in by(g,'record').values()]
 print(rule,len(g),len(ms),round(median(ms),4),[sum(r['critical_error_pct']>x for r in g)for x in [1,2,3,5]])
print('R06 0 to 1', [round(x['saving_pct'],4)for x in interval if x['record']=='R06'])
for (k,s),rows in by(read('present_cost'),'chemistry','method').items():
 assert [int(x['cap_percent'])for x in rows]==[0,2,5]
 for u,v in zip(rows,rows[1:]):assert D(u['NPC_USD'])>D(v['NPC_USD'])
 print(k,s,round(saving(D(rows[0]['NPC_USD']),D(rows[-1]['NPC_USD'])),3))
for (id,),rows in by(read('boundary_cases'),'ID').items():
 print(id,round(saving(D(rows[0]['value']),D(rows[-1]['value'])),3))
# Candidates subject to the same 2 percent achieved-loss ceiling.
pool=defaultdict(list)
for r in read('alternatives',R):
 pool['10',r['inputs']].append((D(r['cap_percent']),D(r['loss_percent']),D(r['renewable_percent']),D(r['annual_USD'])))
for r in read('generation',R):
 if D(r['cap_percent'])<=2:
  pool['15',r['system']].append((D(r['cap_percent']),D(r['achieved_loss_percent']),D(r['PV_share'])+D(r['WT_share']),D(r['annual_USD'])))
assert len(pool)==9 and sum(map(len,pool.values()))==45
def choice(rows,floor):
 def best(local):
  return min((p for cap,l,g,p in rows if (not local or cap==2)and l<=2 and g>=floor),default=None)
 a,b=best(True),best(False)
 return ('neither' if b==None else 'restored' if a==None else 'cheaper' if b<a else 'same',a,b)
segments=[]
for (ref,s),rows in pool.items():
 left=0
 for end in sorted({r[2] for r in rows}|{D(100)}):
  outcome,a,b=choice(rows,end)
  segments.append(dict(ref=ref,case=s,above_pct=left,through_pct=end,outcome=outcome,local_USD=a,expanded_USD=b,saving_USD=None if a==None else a-b))
  left=end
write('share_segments',segments)
for r in read('paired_choice',V):
 status,a,b=choice(pool[r['ref'],r['case']],D(r['renewable_min_pct']))
 assert status==dict(same_cost='same',lower_cost='cheaper',eligibility_restored='restored',neither_qualifies='neither')[r['outcome']]
 assert all(x==(D(y) if y else None)for x,y in [(a,r['origin_2_USD_year']),(b,r['all_USD_year'])])
base=[choice(rows,90)[0]for rows in pool.values()]
left=0;counts=[]
for end in sorted({r['through_pct']for r in segments}):
 labels=[choice(rows,end)[0]for rows in pool.values()];t=Counter(labels)
 counts.append(dict(above_pct=left,through_pct=end,affected=t['cheaper']+t['restored'],**{q:t[q]for q in ['same','cheaper','restored','neither']},same_pattern_as_90=labels==base))
 left=end
write('share_counts',counts)
print('90 pattern',[(a['above_pct'],a['through_pct'])for a in counts if a['same_pattern_as_90']])
print('max',[(a['above_pct'],a['through_pct'],a['affected'])for a in counts if a['affected']==max(x['affected']for x in counts)])
margins=[]
for (ref,case),rows in pool.items():
 out,local,c=choice(rows,90)
 if out=='cheaper':
  margins.append(dict(ref=ref,case=case,critical_price_error_pct=100*(local-c)/(local+c),lower_saving_3pct=local*D('0.97')-c*D('1.03'),lower_saving_5pct=local*D('0.95')-c*D('1.05')))
  print(margins[-1])
write('price_margins',margins)
