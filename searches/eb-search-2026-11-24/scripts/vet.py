import pandas as pd, numpy as np, search
from astropy.timeseries import BoxLeastSquares
from astropy.coordinates import SkyCoord; import astropy.units as u
d=pd.read_csv('xm2.csv'); C=SkyCoord(d.ra.values*u.deg,d.dec.values*u.deg)
L=[64143376,53820968,47592912,52914861,96795845,96387897,96517332,65538814,97843298,96446847]
out=[]
for tic in L:
    r=d[d.tic==tic].iloc[0]
    t,f,h=search.load(search.bytic[tic]); o=np.argsort(t); t,f=t[o],f[o]
    fd=search.detrend(t,f,1.5) if tic not in (65538814,) else f
    P0=r.P*2 if r.depth_half>0.3*r.depth else r.P
    bls=BoxLeastSquares(t,fd); per=np.linspace(P0*0.995,P0*1.005,4000)
    res=bls.power(per,[0.04,0.06,0.08,0.1,0.13,0.16,0.2,0.25]); j=np.argmax(res.power)
    P=res.period[j]; t0=res.transit_time[j]; dur=res.duration[j]
    st=bls.compute_stats(P,dur,t0)
    # secondary search: depth vs phase
    ph=((t-t0)/P)%1
    bins=np.linspace(0,1,201); idx=np.digitize(ph,bins)-1
    prof=np.array([np.median(fd[idx==k]) if np.any(idx==k) else np.nan for k in range(200)])
    msk=(np.abs(bins[:-1]-0.0)>0.05)&(np.abs(bins[:-1]-1)>0.05)
    ks=np.nanargmin(np.where(msk,prof,np.nan)); sec_ph=bins[ks]; sec_dep=1-prof[ks]
    pri_dep=1-np.nanmin(prof)
    # Neighbours in sample with commensurate period
    sep=C.separation(SkyCoord(r.ra*u.deg,r.dec*u.deg)).arcsec
    nb=d[(sep<300)&(d.tic!=tic)].copy(); nb['sep']=sep[(sep<300)&(d.tic!=tic)]
    rat=nb.P/P; nb=nb[np.any([np.abs(rat-x)<0.003*x for x in (0.25,0.5,1,2)],axis=0)]
    out.append(dict(tic=tic,tmag=r.tmag,P=P,t0=t0+0,dur_h=dur*24,pri=pri_dep,sec=sec_dep,sec_phase=sec_ph,odd=st['depth_odd'][0],even=st['depth_even'][0],
                    n_ecl=int(np.sum(st['per_transit_count']>0)),samePnb=';'.join(f"{int(a)}(T={b:.1f},{c:.0f}\",d={e:.4f})" for a,b,c,e in zip(nb.tic,nb.tmag,nb.sep,nb.depth))))
o=pd.DataFrame(out); pd.set_option('display.width',250); print(o.to_string()); o.to_csv('vet.csv',index=False)
