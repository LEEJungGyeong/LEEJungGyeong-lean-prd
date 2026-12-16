#!/usr/bin/env python3
"""Actual interview descriptive calculation; not V1 lock-based analyzer."""
import csv,json
from fractions import Fraction
from pathlib import Path
p=Path(__file__).resolve().parent
with (p/'participant-measurements.csv').open(encoding='utf-8',newline='') as f: rows=list(csv.DictReader(f))
assert len(rows)==len({r['participant_id'] for r in rows})==7
sel=[r for r in rows if r['eligible_c1']=='1']
assert len(sel)==5 and all(r['consent']==r['external_to_dev_team']=='1' for r in sel)
for r in sel:
 assert 3<=int(r['reviewers'])<=30 and int(r['m1_binary'])==int(int(r['operator_min_for_m1'])>=120)
k=sum(int(r['m1_binary']) for r in sel); n=len(sel); rate=Fraction(k,n)*100
rv=sum(int(r['reviewers']) for r in sel);rq=sum(int(r['requested_reviews']) for r in sel)
print(json.dumps({'source':'actual interview self-report; researcher confirmations','eligible_ids':[r['participant_id'] for r in sel],'excluded_ids':[r['participant_id'] for r in rows if r not in sel],'participants_total':len(rows),'n':n,'observations':n,'numerator':k,'m1_percent':float(rate),'numeric_threshold_comparison':'PASS_BOUNDARY' if rate>=60 else 'FAIL_BOUNDARY' if rate<40 else 'GREY','mean_reported_minutes_or_upper_bound':sum(int(r['operator_min_for_m1']) for r in sel)/n,'reviews':rv,'requested_reviews':rq,'request_percent':float(Fraction(rq,rv)*100),'formal_v1_cycle':'NOT_RUN'},ensure_ascii=False,indent=2))
