"""Global check: refit the full light-curve model from random outer orbits (period, phase, shape, tilt,
orientation, third-star mass). Are there other orbits that fit as well?"""
import os; WORK=os.environ.get('T3_WORK','work')   # scratch folder for inputs/outputs (see ../README.md)
import sys,time,json; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np, photodyn as PD, fitlc as F, priors as PR
from multiprocessing import Pool
m=F.m; N=PD.NAMES; m.u=(0.47,0.19)
ALL=['m1','m2','m3','P1','Tc1','h1','k1','i1','P2','Tp2','h2','k2','i2','O2','R1','R2','fr','l3']
pr=lambda q: PR.prior(q,N)
best=json.load(open(WORK+'/fit_best.json'))
def one(seed):
    rng=np.random.default_rng(seed); p={k:best[k] for k in N}
    e2=rng.uniform(0,0.6); w2=rng.uniform(0,2*np.pi); p['P2']=rng.uniform(1500,3200)
    p['Tp2']=2680+rng.uniform(-0.5,0.5)*p['P2']; p['h2']=np.sqrt(e2)*np.sin(w2); p['k2']=np.sqrt(e2)*np.cos(w2)
    p['i2']=np.degrees(np.arccos(rng.uniform(-0.98,0.98))); p['O2']=rng.uniform(-180,180); p['m3']=rng.uniform(0.2,2.0)
    start={k:p[k] for k in ['m3','P2','Tp2','i2','O2']}; start['e2']=e2
    t0=time.time()
    try:
        for it in range(2): p,r=F.fit(p,ALL,prior=pr,max_nfev=120)
        q=[p[n] for n in N]; c2=float(np.sum(m.resid(q)**2)); pc=float(np.sum(pr(q)**2))
    except Exception as ex:
        return dict(seed=seed,chi2=1e99,err=repr(ex))
    return dict(seed=seed,chi2=c2,prior=pc,p=p,start=start,sec=time.time()-t0)
if __name__=='__main__':
    s0,ns,budget=int(sys.argv[1]),int(sys.argv[2]),float(sys.argv[3]); t0=time.time(); out=[]
    with Pool(4) as pool:
        for r in pool.imap_unordered(one,range(s0,s0+ns)):
            out.append(r); p=r.get('p',{})
            print(r['seed'],round(r['chi2'],1),round(r.get('prior',0),1),{k:round(p[k],3) for k in ['m1','m2','m3','P2','i2','O2','l3'] if k in p},round(r.get('sec',0)),flush=True)
            json.dump(out,open(WORK+f'/multistart_{s0}.json','w'))
            if time.time()-t0>budget: pool.terminate(); break
