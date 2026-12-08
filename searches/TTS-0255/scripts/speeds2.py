import numpy as np, pandas as pd
from speeds import *
def post(d,L,n=600,vesc=550.,seed=3,rv_override=None):
    vt,rg,vr,dist=mc(d,n=n,seed=seed,rv_override=rv_override)
    # draws are from likelihood with flat prior in parallax (prior on d ~ d^-2); reweight to d^2 exp(-d/L)
    w=np.where(np.isfinite(dist),dist**4*np.exp(-dist/L),0.0)
    w=w/np.nansum(w,1,keepdims=True)
    pg=np.nansum(w*(vt>vesc),1)
    ess=1/np.nansum(w**2,1)
    # weighted median speed
    idx=np.argsort(np.where(np.isfinite(vt),vt,1e9),1)
    vs=np.take_along_axis(vt,idx,1); ws=np.take_along_axis(w,idx,1); cw=np.cumsum(ws,1)
    med=np.take_along_axis(vs,(cw<0.5).sum(1,keepdims=True).clip(0,n-1),1)[:,0]
    lo=np.take_along_axis(vs,(cw<0.025).sum(1,keepdims=True).clip(0,n-1),1)[:,0]
    return pd.DataFrame(dict(source_id=d.source_id.values,v_med=med,v_lo=lo,p=pg,ess=ess,d_med=np.nan))
if __name__=="__main__":
    d=pd.read_csv("strict400_all.csv")
    for L in (3.,6.):
        o=pd.concat([post(d.iloc[i:i+4000],L) for i in range(0,len(d),4000)])
        o.to_csv(f"post_L{L:g}.csv",index=False)
        print(L,"P>0.95:",(o.p>0.95).sum(),"v_lo>550:",(o.v_lo>550).sum(),"P>0.5:",(o.p>0.5).sum())
