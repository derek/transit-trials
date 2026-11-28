import os; WORK=os.environ.get('T3_WORK','work')   # scratch folder for inputs/outputs (see ../README.md)
import sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np, pandas as pd
from scipy.optimize import least_squares
from ecl import blocked_fraction as bf
z=np.load(WORK+'/lc2min.npz'); t,f,e,s=z['t'],z['f'],z['e'],z['s']
P=20.588776/2; T0=1603.567276
HW=0.45   # window half-width (d)
def model(p,tt,free_tau=True):
    tc,b,tau=p
    d=np.sqrt(b*b+((tt-tc)/tau)**2)
    return 1-0.5*bf(d,1,1)
def fit_event(tc0,p0=(1.6,0.045),fix_tau=None):
    w=np.abs(t-tc0)<HW
    tt,ff,ee=t[w],f[w],e[w]
    if w.sum()<0.75*2*HW*720: return None
    if (np.abs(tt-tc0)<0.08).sum()<0.9*0.16*720: return None
    def res(p):
        if fix_tau: p=(p[0],p[1],fix_tau)
        m=model(p,tt)
        A=np.vstack([m,m*(tt-tc0),m*(tt-tc0)**2]).T
        c,*_=np.linalg.lstsq(A/ee[:,None],ff/ee,rcond=None)
        return (ff-A@c)/ee
    best=None
    for dt in (-0.01,0,0.01):
        x0=[tc0+dt,p0[0]]+([] if fix_tau else [p0[1]])
        r=least_squares(res,x0,x_scale=[0.001,0.01]+([] if fix_tau else [0.001]),bounds=([-np.inf,0.5]+([] if fix_tau else [0.01]),[np.inf,1.995]+([] if fix_tau else [0.2])))
        if best is None or r.cost<best.cost: best=r
    r=best; n=len(tt)-len(r.x)-3; chi2r=2*r.cost/n
    cov=np.linalg.pinv(r.jac.T@r.jac)*chi2r; sig=np.sqrt(np.diag(cov))
    p=list(r.x)+([fix_tau] if fix_tau else []); sig=list(sig)+([0] if fix_tau else [])
    depth=1-model((0,p[1],p[2]),np.array([0.]))[0]
    dur=2*p[2]*np.sqrt(max(4-p[1]**2,0))
    return dict(tc=p[0],e_tc=sig[0],b=p[1],e_b=sig[1],tau=p[2],e_tau=sig[2],depth=depth,dur=dur,chi2r=chi2r,n=len(tt),sec=int(np.median(s[w])))
if __name__=='__main__':
    ks=np.arange(np.floor((t.min()-T0)/P),np.ceil((t.max()-T0)/P)+1)
    rows=[]
    # two passes: second pass re-centred on measured time
    for k in ks:
        r=fit_event(T0+k*P)
        if r is None: continue
        r2=fit_event(r['tc'],p0=(r['b'],r['tau'])) or r
        r2['k']=int(k); rows.append(r2)
    df=pd.DataFrame(rows); df.to_csv(WORK+'/events_free.csv',index=False)
    print(len(df)); print(df.round(5).to_string())
