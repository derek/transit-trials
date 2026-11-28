"""Global search for the outer orbit with a cheap surrogate: fit eclipse mid-times, impact parameters and
crossing speeds (measured per eclipse) with the N-body model. Many random starts."""
import os; WORK=os.environ.get('T3_WORK','work')   # scratch folder for inputs/outputs (see ../README.md)
import sys,time,json; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np, pandas as pd, photodyn as PD
from scipy.optimize import least_squares
from multiprocessing import Pool
m=PD.Model()
pri=pd.read_csv(WORK+'/events_free.csv'); sec=pd.read_csv(WORK+'/events_sec.csv')
n=len(m.cen); tc=np.full(n,np.nan); etc=np.full(n,np.nan); b=np.full(n,np.nan); eb=np.full(n,np.nan); tau=np.full(n,np.nan)
for j in range(n):
    d=(pri if m.typ[j]==0 else sec); r=d[d.k==m.k[j]]
    if len(r)==0: continue
    r=r.iloc[0]
    if m.typ[j]==1 and (r.b>1.97 or r.e_tc*1440>6): continue
    tc[j]=r.tc; etc[j]=max(r.e_tc,0.35/1440); b[j]=r.b; eb[j]=0.01 if m.typ[j]==0 else 0.02
    if m.typ[j]==0: tau[j]=r.tau
ok=np.isfinite(tc); okt=np.isfinite(tau)
FREE=['m3','P1','Tc1','h1','k1','i1','P2','Tp2','h2','k2','i2','O2']
def full(x):
    d=dict(zip(FREE+['s'],x)); s=d['s']
    return [0.95,0.95,d['m3'],d['P1'],d['Tc1'],d['h1'],d['k1'],d['i1'],d['P2'],d['Tp2'],d['h2'],d['k2'],d['i2'],d['O2'],s/2,s/2,1.0,0.0]
SOFT=[1.0]
def res(x):
    try:
        to,bm,vs,fr=m.conj(full(x))
    except Exception:
        return np.full(ok.sum()*2+okt.sum(),1e3)
    s=x[-1]
    dT=to[ok]-tc[ok]; sg=np.hypot(etc[ok],SOFT[0]/1440.); A=np.vstack([np.ones(ok.sum()),m.cen[ok]-2680.]).T
    cf,*_=np.linalg.lstsq(A/sg[:,None],dT/sg,rcond=None); r1=(dT-A@cf)/sg
    r2=(bm[ok]/(s/2)-b[ok])/eb[ok]; r3=((s/2)/vs[okt]-tau[okt])/(0.02*tau[okt])
    r=np.concatenate([r1,r2,r3]); r[~np.isfinite(r)]=1e3
    return r
LO=[0.05,10.29419,2684.4559,-0.6,0.3,80,1500,-1e5,-0.85,-0.85,1,-180,1.2]
HI=[3.0,10.29421,2684.4561,0.6,0.9,89.9,3500,1e5,0.85,0.85,179,180,2.6]
def one(seed):
    rng=np.random.default_rng(seed)
    e1=0.515; w=np.radians(7); e2=rng.uniform(0,0.6); w2=rng.uniform(0,2*np.pi); P2=rng.uniform(1900,2700)
    x0=[rng.uniform(0.2,1.8),10.2942,2684.456,np.sqrt(e1)*np.sin(w),np.sqrt(e1)*np.cos(w),85.3,P2,2680+rng.uniform(-0.5,0.5)*P2,
        np.sqrt(e2)*np.sin(w2),np.sqrt(e2)*np.cos(w2),np.degrees(np.arccos(rng.uniform(-0.95,0.95))),rng.uniform(-180,180),1.8]
    t0=time.time()
    try:
        # stage 1: inner-orbit parameters only (so the random outer orbit starts from a sensible inner fit)
        SC=np.array([0.3,1e-5,1e-3,0.01,0.01,1,100,100,0.1,0.1,10,10,0.1])
        fu=lambda u: res(u*SC)
        SOFT[0]=3.0
        r=least_squares(fu,np.array(x0)/SC,bounds=(np.array(LO)/SC,np.array(HI)/SC),diff_step=1e-3,max_nfev=200,ftol=1e-7,xtol=1e-9)
        SOFT[0]=0.0
        r=least_squares(fu,r.x,bounds=(np.array(LO)/SC,np.array(HI)/SC),diff_step=1e-3,max_nfev=400,ftol=1e-8,xtol=1e-9)
        r.x=r.x*SC
        return dict(seed=seed,st=int(r.status),chi2=float(2*r.cost),x=r.x.tolist(),nfev=int(r.nfev),sec=time.time()-t0)
    except Exception as ex:
        return dict(seed=seed,chi2=1e99,x=x0,err=repr(ex))
if __name__=='__main__':
    s0=int(sys.argv[1]); ns=int(sys.argv[2]); budget=float(sys.argv[3])
    t0=time.time(); out=[]
    with Pool(4) as pool:
        for r in pool.imap_unordered(one,range(s0,s0+ns)):
            out.append(r); print(r['seed'],r.get('st'),round(r['chi2'],1),r.get('nfev'),round(r.get('sec',0),1),np.round(r['x'],3).tolist(),flush=True)
            if time.time()-t0>budget: pool.terminate(); break
    json.dump(out,open(WORK+f'/search_{s0}.json','w'))
    print('ndata',ok.sum()*2+okt.sum())
