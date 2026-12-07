import json, sys, numpy as np
f=sys.argv[1] if len(sys.argv)>1 else 'dev/raw.jsonl'
R=[json.loads(l) for l in open(f)]
for r in R:
    if 'fold' in r:
        fo=r['fold']; un=(fo['odd_even_sigma'] or 0)>5 and (fo['odd_even_diff_over_range'] or 0)>0.05
        r['orbital_period_d']=r['spacing_period_d']*(2 if (un or r['kind']=='smooth') else 1)
M=[r for r in R if not r.get('not_measured')]
q=[r for r in M if r['group']=='quiet']
qs=sorted((r['smooth']['strength'] for r in q),reverse=True); qb=sorted((r['box']['strength'] for r in q),reverse=True); k=int(__import__('os').environ.get('K','0')); cs=qs[k]; cb=qb[k]
if len(sys.argv)>3: cs,cb=float(sys.argv[2]),float(sys.argv[3])
print('cutoffs smooth %.1f box %.1f; not measured %d'%(cs,cb,len(R)-len(M)))
def found(r): return r['smooth']['strength']>cs or r['box']['strength']>cb
def pr(r,mult): 
    t=float(r['truth_period']); 
    return any(abs(r['orbital_period_d']/(t*m)-1)<0.015 for m in mult) if 'orbital_period_d' in r else False
for g in ('detached','contact'):
    rr=[r for r in M if r['group']==g]
    n=len(rr); fo=[r for r in rr if found(r)]
    print(g,n,'found',len(fo),'strict',sum(pr(r,[1]) for r in fo),'lenient',sum(pr(r,[.5,1,2]) for r in fo),
          'spacing-based strict(2x)',sum(abs(r['spacing_period_d']*2/float(r['truth_period'])-1)<.015 for r in fo))
rr=[r for r in M if r['group']=='rotator']
fo=[r for r in rr if found(r)]
print('rotator',len(rr),'found',len(fo),'eclipse-like',sum(r.get('kind')=='eclipse-like' for r in fo),'period strict(1x)',sum(abs(r['spacing_period_d']/float(r['truth_period'])-1)<.015 for r in fo))
