#!/usr/bin/env python3
"""Descriptive calculation only; not the V1 cycle engine or a formal decision."""
from pathlib import Path
import csv,json
p=Path(__file__).resolve().parent
with (p/'interview-raw.csv').open(encoding='utf-8',newline='') as f: rows=list(csv.DictReader(f))
assert len(rows)==len({r['participant_id'] for r in rows})==7
for r in rows:
 for k in ['reviewers','first_review_min_low','first_review_min_high','followup_min_low','followup_min_high','requested_reviews']: r[k]=int(r[k])
 assert 0<=r['requested_reviews']<=r['reviewers']
 assert 0<=r['first_review_min_low']<=r['first_review_min_high'] and 0<=r['followup_min_low']<=r['followup_min_high']
 r['total_low']=r['first_review_min_low']+r['followup_min_low'];r['total_high']=r['first_review_min_high']+r['followup_min_high']
 r['threshold_class']='yes' if r['total_low']>=120 else 'no' if r['total_high']<120 else 'uncertain'
def calc(rs):
 n=len(rs); k=sum(r['threshold_class']=='yes' for r in rs); uncertain=sum(r['threshold_class']=='uncertain' for r in rs); rev=sum(r['reviewers'] for r in rs); requests=sum(r['requested_reviews'] for r in rs)
 return dict(ids=[r['participant_id'] for r in rs],n=n,above_120=k,uncertain=uncertain,rate_pct=100*k/n,total_minutes_low=sum(r['total_low'] for r in rs),total_minutes_high=sum(r['total_high'] for r in rs),mean_minutes_low=sum(r['total_low'] for r in rs)/n,mean_minutes_high=sum(r['total_high'] for r in rs)/n,reviewers=rev,requested=requests,request_pct=100*requests/rev)
result={'status':'DESCRIPTIVE_ONLY','formal_decision':'NOT_RUN','reason':'사전 lock·승인·정확한 관찰 시각 미확인, 기존 E1 기간과 다름, 적격 및 시간 단위 미확인','all':calc(rows),'size_only_candidates':calc([r for r in rows if 3<=r['reviewers']<=30]),'sensitivity_without_C':calc([r for r in rows if r['participant_id'] in 'ABDF']),'per_participant':[{k:r[k] for k in ['participant_id','total_low','total_high','threshold_class']} for r in rows]}
print(json.dumps(result,ensure_ascii=False,indent=2))
