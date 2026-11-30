"""Light-travel-time orbit fits for the pairs that beat their own 12 copies by 5x: the sweep's run_raw fit for all,
then a 160-period scan (period held fixed at each, best polished free) for pairs with at least 7 sectors."""
import sys, json, os, numpy as np, pandas as pd
from multiprocessing import Pool
sys.path.insert(0,'/root/work5/scripts'); import fit_ltte as F
_bq=F.brentq
def _safe(*a,**k):
    try: return _bq(*a,**k)
    except ValueError: return float('nan')
F.brentq=_safe
os.makedirs('/root/work5/fits',exist_ok=True)
def raw(t):
    try: r=F.run_raw(t)
    except Exception as e: r={'tic':t,'err':repr(e)[:200]}
    json.dump(r,open(f'/root/work5/fits/{t}.json','w'),default=float); return r
def fixed(a):
    t,P=a
    try: r=F.run_raw(t,fixP=P); return t,P,r['chi2r_scaled_from']
    except Exception: return t,P,np.inf
if __name__=='__main__':
    R=pd.read_csv('/root/work5/ceiling_result.csv'); tics=[int(x) for x in R[R.pass5x].tic]
    with Pool(4) as p: res=dict((r['tic'],r) for r in p.map(raw,tics))
    many=[int(x) for x in R[R.pass5x&(R.nsec>=7)].tic]; jobs=[]
    for t in many:
        T,*_=F.series_raw(t); span=T.max()-T.min()
        jobs+=[(t,float(P)) for P in np.exp(np.linspace(np.log(100),np.log(1.5*span),160))]
    with Pool(4) as p: sc=p.map(fixed,jobs,chunksize=4)
    out={}
    for t in many:
        rr=sorted([r for r in sc if r[0]==t],key=lambda r:r[1]); P=np.array([r[1] for r in rr]); c=np.array([r[2] for r in rr])
        i=int(np.argmin(c)); far=np.abs(np.log(P/P[i]))>np.log(1.15); j=int(np.flatnonzero(far)[np.argmin(c[far])])
        out[t]=dict(best_grid_P=float(P[i]),best_grid_chi2r=float(c[i]),second_P=float(P[j]),second_chi2r=float(c[j]),raw_P=res[t].get('P2'),raw_chi2r=res[t].get('chi2r_scaled_from'))
        print(t,out[t],flush=True)
    json.dump(out,open('/root/work5/period_scan.json','w'),indent=1); print('FITDONE')
