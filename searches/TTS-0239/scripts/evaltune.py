import json, sys, numpy as np
def load(f,keyed=False):
    return [json.loads(l) for l in open(f)]
rows=load('dev/raw7.jsonl')+load('spent_raw7.jsonl')
M=[r for r in rows if not r.get('not_measured')]
def pr(r,mult): t=float(r['truth_period']); return any(abs(r['orbital_period_d']/(t*m)-1)<.015 for m in mult)
q=[r for r in M if r['group']=='quiet']; print('quiet',len(q),'flagged',sum(r['found'] for r in q))
eb=[r for r in M if r['group'] in('detached','contact')]
for g in ('detached','contact'):
    rr=[r for r in eb if r['group']==g]; fo=[r for r in rr if r['found']]
    print(g,len(rr),'found',len(fo),'strict',sum(pr(r,[1]) for r in fo),'lenient',sum(pr(r,[.5,1,2]) for r in fo))
fo=[r for r in eb if r['found']]
print('EB all',len(eb),'found',len(fo),'strict',sum(pr(r,[1]) for r in fo),'lenient',sum(pr(r,[.5,1,2]) for r in fo))
ro=[r for r in M if r['group']=='rotator']; print('rot',len(ro),'eclipse-like',sum(r['found'] and r['kind']=='eclipse-like' for r in ro))
print('not measured',len(rows)-len(M))
