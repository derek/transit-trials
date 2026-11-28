import os; WORK=os.environ.get('T3_WORK','work')   # scratch folder for inputs/outputs (see ../README.md)
import sys,time,json; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np, photodyn as PD, fitlc as F, priors as PR
m=F.m; N=PD.NAMES; m.u=(0.47,0.19)
ALL=['m1','m2','m3','P1','Tc1','h1','k1','i1','P2','Tp2','h2','k2','i2','O2','R1','R2','fr','l3']
tag=sys.argv[1]; p=json.load(open(sys.argv[2])); fix=[]; usepr=True
for kv in sys.argv[3:]:
    if kv=='noprior': usepr=False; continue
    k,v=kv.split('=')
    if v.endswith('!'): fix.append(k); v=v[:-1]
    p[k]=float(v)
pr=(lambda q: PR.prior(q,N)) if usepr else None
free=[a for a in ALL if a not in fix]
t0=time.time()
for it in range(3):
    p,r=F.fit(p,free,prior=pr,max_nfev=300)
q=[p[n] for n in N]; res=m.resid(q); c2=float(np.sum(res**2)); pc=float(np.sum(PR.prior(q,N)**2))
e1=p['h1']**2+p['k1']**2; e2=p['h2']**2+p['k2']**2
print(tag,'chi2 data',round(c2,1),'prior',round(pc,2),'status',r.status,'sec',round(time.time()-t0))
print({k:round(v,5) for k,v in p.items()}, 'e1',round(e1,4),'w1',round(np.degrees(np.arctan2(p['h1'],p['k1'])),2),'e2',round(e2,4),'w2',round(np.degrees(np.arctan2(p['h2'],p['k2'])),1),flush=True)
p['chi2']=c2; p['prior']=pc; json.dump(p,open(WORK+f'/fit_{tag}.json','w'))
