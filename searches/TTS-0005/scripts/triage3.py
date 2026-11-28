import json,pandas as pd,numpy as np, gates
def load(fn):
    R=[json.loads(l) for l in open(fn)]; rows=[]
    for r in R:
        if 'peaks' not in r: continue
        ref=np.median(np.sort([p['dchi'] for p in r['peaks']])[:3])
        for k,p in enumerate(r['peaks']):
            p=dict(p); p['contrast']=p['dchi']/ref if ref>0 else 0
            rows.append(dict(tic=r['tic'],rank=k,P=p['P'],sde=p['sde'],contrast=p['contrast'],p=p))
    return pd.DataFrame(rows), sum('err' in r for r in R)
D,ed=load('res_K.jsonl'); N,en=load('res_K_inv.jsonl')
print('stars real',D.tic.nunique(),'err',ed,' null',N.tic.nunique(),'err',en)
print('null max SDE (any peak):',N.sde.max(),' real max',D.sde.max())
# full G0 (without SDE) on the null -> highest SDE among null peaks passing other G0 criteria
N['ok_nosde']=[gates.g0_search(p,-1e9)[0] for p in N.p]
D['ok_nosde']=[gates.g0_search(p,-1e9)[0] for p in D.p]
nm=N[N.ok_nosde].sde.max()
print('null max SDE among peaks passing other G0 criteria:',nm)
for thr in [9,10,12,15,nm]:
    print('thr %.2f: null pass %d, real pass %d'%(thr,(N.ok_nosde&(N.sde>thr)).sum(),(D.ok_nosde&(D.sde>thr)).sum()))
N.drop(columns='p').to_csv('null_peaks.csv',index=False); D.drop(columns='p').to_csv('real_peaks.csv',index=False)
