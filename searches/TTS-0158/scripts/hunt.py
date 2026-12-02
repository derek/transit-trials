import json, numpy as np
from transit import data, single
TIC=401789773
out={}
def run(L,label):
    ev=single.search(L,thr=5.0); nu=single.search(L,sign=-1,thr=5.0)
    ev=sorted(ev,key=lambda e:-e[3]); nu=sorted(nu,key=lambda e:-e[3])
    print(label,'sectors',sorted(set(L['s'].tolist())),'pts',len(L['t']))
    print(' real top:',[(round(e[0],2),e[1],round(e[2]*1e6),round(e[3],1),e[4]) for e in ev[:8]])
    print(' flipped top:',[(round(e[0],2),e[1],round(e[2]*1e6),round(e[3],1),e[4]) for e in nu[:8]])
    return dict(real=ev,null=nu)
L=data.load(TIC,'tess-spoc'); out['tess-spoc']=run(L,'SPOC FFI')
try:
    Q=data.load(TIC,'qlp'); out['qlp']=run(Q,'QLP')
except Exception as e: print('qlp',e)
json.dump(out,open('hunt.json','w'),default=float)
# planted dips: 0.7% x 10.7 h box-ish (trapezoid) at random in-data times, SPOC
rs=np.random.default_rng(11); rec=[]
for i in range(60):
    LL={k:(v.copy() if hasattr(v,'copy') else v) for k,v in L.items()}
    good=np.where((LL['q']==0)&np.isfinite(LL['f']))[0]; tc=LL['t'][rs.choice(good)]
    dur=10.7/24; depth=0.0070
    x=np.abs(LL['t']-tc)/(dur/2); prof=np.clip((1-x)/0.15,0,1)  # ingress ~ 8% of duration
    LL['f']=LL['f']*(1-depth*prof)
    ev=single.search(LL,thr=5.0)
    hit=[e for e in ev if abs(e[0]-tc)<dur/2]
    rec.append(dict(tc=float(tc),found=bool(hit),ses=float(max([e[3] for e in hit],default=0))))
f=np.mean([r['found'] for r in rec]); print('planted found',sum(r['found'] for r in rec),'/60; median SES',np.median([r['ses'] for r in rec]))
json.dump(rec,open('planted.json','w'))
