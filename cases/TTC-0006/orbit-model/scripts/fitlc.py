"""Least-squares fit of the full photodynamical model to all eclipse windows."""
import os; WORK=os.environ.get('T3_WORK','work')   # scratch folder for inputs/outputs (see ../README.md)
import sys,time,json; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np, photodyn as PD
from scipy.optimize import least_squares
m=PD.Model()
N=PD.NAMES
SC=dict(m1=0.1,m2=0.1,m3=0.3,P1=1e-5,Tc1=1e-3,h1=0.01,k1=0.01,i1=1,P2=100,Tp2=100,h2=0.1,k2=0.1,i2=10,O2=10,R1=0.1,R2=0.1,fr=0.1,l3=0.1)
LO=dict(m1=0.5,m2=0.5,m3=0.02,P1=10.28,Tc1=2684.3,h1=-0.6,k1=0.3,i1=80,P2=1200,Tp2=-1e5,h2=-0.9,k2=-0.9,i2=0.5,O2=-360,R1=0.4,R2=0.4,fr=0.2,l3=0.0)
HI=dict(m1=1.6,m2=1.6,m3=5.0,P1=10.31,Tc1=2684.6,h1=0.6,k1=0.9,i1=89.99,P2=4000,Tp2=1e5,h2=0.9,k2=0.9,i2=179.5,O2=360,R1=1.6,R2=1.6,fr=3.0,l3=0.9)
def fit(p0,free,prior=None,max_nfev=400,verbose=0):
    p0=dict(p0); idx=[N.index(f) for f in free]
    sc=np.array([SC[f] for f in free]); base=np.array([p0[n] for n in N],float)
    lo=(np.array([LO[f] for f in free])-base[idx])/sc; hi=(np.array([HI[f] for f in free])-base[idx])/sc
    def fu(u):
        p=base.copy(); p[idx]=base[idx]+u*sc
        try: r=m.resid(p)
        except Exception: return np.full(len(m.t)+(len(prior(p)) if prior else 0),1e3)
        if prior: r=np.concatenate([r,prior(p)])
        r[~np.isfinite(r)]=1e3
        return r
    u0=np.zeros(len(idx))
    r=least_squares(fu,u0,bounds=(lo,hi),diff_step=1e-3,max_nfev=max_nfev,ftol=1e-9,xtol=1e-10,verbose=verbose)
    p=base.copy(); p[idx]=base[idx]+r.x*sc
    return dict(zip(N,p.tolist())),r
if __name__=='__main__':
    x=[1.591, 10.2942, 2684.456, 0.083, 0.712, 84.93, 2335.67, 2109.0, 0.05, -0.002, 105.665, -68.049, 1.814]
    p0=dict(m1=0.95,m2=0.95,m3=x[0],P1=x[1],Tc1=x[2],h1=x[3],k1=x[4],i1=x[5],P2=x[6],Tp2=x[7],h2=x[8],k2=x[9],i2=x[10],O2=x[11],R1=x[12]/2,R2=x[12]/2,fr=1.0,l3=0.0)
    t0=time.time()
    print('start chi2',np.sum(m.resid([p0[n] for n in N])**2),len(m.t))
    p,r=fit(p0,['P1','Tc1','h1','k1','i1','R1','R2'],max_nfev=60); print('inner only',2*r.cost,time.time()-t0)
    p,r=fit(p,['m3','P1','Tc1','h1','k1','i1','P2','Tp2','h2','k2','i2','O2','R1','R2','fr','l3'],max_nfev=300); print('all',2*r.cost,r.status,r.nfev,time.time()-t0)
    print(json.dumps(p,indent=0)); json.dump(p,open(WORK+'/fit_a.json','w'))
