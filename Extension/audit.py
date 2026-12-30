"""Offline reconciliation of search counts, reuse, and the reported sensitivity analyses."""
import csv,hashlib,re,unicodedata
from collections import Counter
from pathlib import Path
from decimal import Decimal as D
here=Path(__file__).resolve().parent
def read(n):
 with (here/(n+'.csv')).open(encoding='utf-8-sig')as f:return list(csv.DictReader(f))
def nt(s):return re.sub('[^a-z0-9]+','',unicodedata.normalize('NFKD',s.lower()))
items=read('retrieval');seen={};unique={}
assert Counter(r['ID'][0]for r in items)=={'A':200,'B':52,'C':53,'D':250}
for v in items:
 keys=[('doi',v['doi']),('title',nt(v['title'])),('ss',v['paperID'])]
 first=next((seen[k]for k in keys if k[1] and k in seen),v['ID'])
 assert first==v['first']
 for k in keys:
  if k[1]:seen[k]=first
 if first==v['ID']:unique[first]=v
assert len(unique)==502
triage=read('triage');prev=read('prior_followup')
assert len(triage)==502 and set(unique)=={x['ID']for x in triage}
assert sum(bool(x['initial_match'])for x in triage)==46
assert sum(int(x['abstract_seen'])for x in triage)==347
assert len(prev)==82 and [x['record']for x in prev if x['status']=='Annual series added']==['R06']
assert len(set(x['record']for x in prev))==82
pdf=lambda seq:{v['pdf_sha256'] for v in seq if v['access']=='PDF' and v['pdf_sha256']}
assert (len(pdf(triage)),len(pdf(prev)),len(pdf(triage)&pdf(prev)))==(115,48,19)
for r in triage:
 assert int(r['flag'])==int(bool((int(r['metadata_annual']) and int(r['metadata_reliability'])) or int(r['metadata_sweep']) or int(r['pdf_sweep'])))
assert sum(int(x['flag'])for x in triage)==78
assert len(pdf([x for x in triage if int(x['flag'])]))==45
refs=read('added_references')
assert all(unique[v['ID']]['doi']==v['doi'].split('doi.org/')[-1]for v in refs)
original=read('../Reproduction/integrated_screening')
assert {r['record']for r in original if r['first_record']==r['record']and r['harmonized_status']=='Pair not established'}=={v['record']for v in prev}
obs=read('annual_ledger')
assert len(obs)==len(set((x['record'],x['system'],x['method'],x['cap_pct'])for x in obs))==106
assert len(set((x['record'],x['system'],x['method'])for x in obs))==29
assert {x['record']for x in obs if x['record']!='R06'}-{x['initial_match']for x in triage}=={'R18'}
initial=read('../Reproduction/all_annual_changes')
def key(r):return r['record'],r['system'],r['method']
assert {(*key(r),D(r['from_cap']),D(r['to_cap']),D(r['first_USD_year']),D(r['second_USD_year']))for r in initial}=={(*key(r),D(r['cap0']),D(r['cap1']),D(r['cost0']),D(r['cost1']))for r in read('expanded_steps')if r['record']!='R06'}
assert len(read('share_counts'))==38
assert all((x['same_pattern_as_90']=='True')==(D('89.99')<D(x['through_pct'])<=D('91.5')) for x in read('share_counts'))
assert all((int(x['affected'])==9)==(D('97.9')<D(x['through_pct'])<=D('99.6')) for x in read('share_counts'))
a=[x for x in read('share_segments')if x['case']=='Load + solar']
price=lambda r:D(next(v for v in a if D(v['above_pct'])<D(r)<=D(v['through_pct']))['expanded_USD'])
local=D(next(v for v in a if D(v['above_pct'])<90<=D(v['through_pct']))['local_USD'])
assert (local-price(1),price(90)-price(1),local-price(90))==(18285,5706,12579)
for r in read('share_segments'):
 if r['outcome']=='cheaper':assert D(r['local_USD'])>D(r['expanded_USD'])
print('Search totals, annual ledger, original steps and threshold intervals agree.')
