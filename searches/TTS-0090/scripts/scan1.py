"""80-period scan (period held fixed at each) for the one pair that passed every sorting rule."""
import sys, json, numpy as np
from multiprocessing import Pool
sys.path.insert(0,'/root/work5/scripts'); import fit_ltte as F
_bq=F.brentq
def _safe(*a,**k):
    try: return _bq(*a,**k)
    except ValueError: return float('nan')
F.brentq=_safe
T=int(sys.argv[1])
def fixed(P):
    try: r=F.run_raw(T,fixP=P); return P,r['chi2r_scaled_from'],r
    except Exception: return P,np.inf,None
if __name__=='__main__':
    t,*_=F.series_raw(T); span=t.max()-t.min()
    Ps=np.exp(np.linspace(np.log(100),np.log(1.5*span),80))
    with Pool(3) as p: res=p.map(fixed,Ps)
    c=np.array([r[1] for r in res]); i=int(np.argmin(c)); far=np.abs(np.log(Ps/Ps[i]))>np.log(1.15); j=int(np.flatnonzero(far)[np.argmin(c[far])])
    out=dict(tic=T,grid_P=Ps.round(2).tolist(),grid_chi2r=c.round(3).tolist(),best_P=float(Ps[i]),best_chi2r=float(c[i]),best=res[i][2],second_P=float(Ps[j]),second_chi2r=float(c[j]))
    json.dump(out,open(f'/root/work5/scan_{T}.json','w'),indent=1,default=float); print('SCANDONE',out['best_P'],out['best_chi2r'],out['second_P'],out['second_chi2r'])
