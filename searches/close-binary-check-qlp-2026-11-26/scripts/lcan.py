import sys, json, warnings; warnings.filterwarnings('ignore')
sys.path.insert(0,'/mnt/project-files/shared-data'); import lccache as lc
import numpy as np
from astropy.timeseries import BoxLeastSquares, LombScargle
def load(t):
    d=lc.lightcurve(t,'qlp'); m=(d['quality']==0)&np.isfinite(d['kspsap_flux'])&np.isfinite(d['time'])
    tt=d['time'][m]; f=d['kspsap_flux'][m]; s=d['sector'][m]
    f=f.copy()
    for k in np.unique(s): f[s==k]/=np.nanmedian(f[s==k])
    return tt,f,s
def fold(t,f,P,t0,nb=100):
    ph=((t-t0)/P+0.25)%1-0.25
    e=np.linspace(-0.25,0.75,nb+1); c=0.5*(e[1:]+e[:-1])
    idx=np.digitize(ph,e)-1
    med=np.array([np.nanmedian(f[idx==i]) if (idx==i).sum()>5 else np.nan for i in range(nb)])
    err=np.array([1.2533*np.nanstd(f[idx==i])/np.sqrt((idx==i).sum()) if (idx==i).sum()>5 else np.nan for i in range(nb)])
    return c,med,err,ph
res={}
for t,P0 in [(233580770,0.74316),(233075746,0.83303),(353873238,0.96149)]:
    T,F,S=load(t); print('=====',t,'N',len(T),'sectors',len(np.unique(S)),'span',T.min().round(1),T.max().round(1))
    # refine P with BLS on light 2-day-ish detrend: subtract running median over 1 d
    from scipy.ndimage import median_filter
    Fd=np.empty_like(F)
    for k in np.unique(S):
        m=S==k; Fd[m]=F[m]/median_filter(F[m],size=max(5,int(m.sum()/ (np.ptp(T[m])/1.0+1e-9))),mode='nearest')
    bls=BoxLeastSquares(T,F); pg=bls.power(np.linspace(P0*0.999,P0*1.001,2001),[0.02,0.04,0.06,0.08])
    i=np.argmax(pg.power); P=pg.period[i]; t0=pg.transit_time[i]; dur=pg.duration[i]
    # LS of raw flux
    ls=LombScargle(T,F); fr,pw=ls.autopower(minimum_frequency=1/20,maximum_frequency=5,samples_per_peak=10)
    top=np.argsort(pw)[::-1]; pk=[]; 
    for j in top:
        if all(abs(1/fr[j]-p)/p>0.01 for p in pk): pk.append(1/fr[j])
        if len(pk)==5: break
    c,med,err,ph=fold(T,F,P,t0)
    base=np.nanmedian(med[(np.abs(c-0.25)<0.05)|(np.abs(c-0.75)<0.0)|(np.abs(c+0.2)<0.03)])
    prim=1-np.nanmin(med[np.abs(c)<0.05])/base
    sec=1-np.nanmin(med[np.abs(c-0.5)<0.05])/base
    # odd/even at 2P
    ph2=((T-t0)/(2*P)+0.25)%1-0.25
    w=dur/(2*P)/2
    odd=1-np.nanmedian(F[np.abs(ph2)<w]); even=1-np.nanmedian(F[np.abs(ph2-0.5)<w])
    oe_err=np.nanstd(F)*np.sqrt(1/max(1,(np.abs(ph2)<w).sum())+1/max(1,(np.abs(ph2-0.5)<w).sum()))
    # harmonic fit: out-of-eclipse, cos(2pi ph), cos(4 pi ph), sin terms
    phase=((T-t0)/P)%1; oot=(np.abs(((phase+0.5)%1)-0.5)>1.5*dur/P)&(np.abs(phase-0.5)>1.5*dur/P)
    A=np.vstack([np.ones(oot.sum())]+[fn(2*np.pi*k*phase[oot]) for k in (1,2) for fn in (np.cos,np.sin)]).T
    co,*_=np.linalg.lstsq(A,F[oot],rcond=None)
    rms=np.std(F[oot]-A@co); cerr=rms/np.sqrt(oot.sum()/2)
    # per-sector depth (dilution check)
    persec=[]
    for k in np.unique(S):
        m=S==k; ph_k=((T[m]-t0)/P+0.5)%1-0.5
        inn=np.abs(ph_k)<dur/P/2; out=(np.abs(ph_k)>2*dur/P)
        if inn.sum()>10: persec.append((int(k),round(float(1-np.median(F[m][inn])/np.median(F[m][out])),5)))
    r=dict(P=float(P),t0=float(t0),dur_h=float(dur*24),prim=float(prim),sec=float(sec),sec_over_prim=float(sec/prim) if prim>0 else None,
           odd=float(odd),even=float(even),oe_sig=float(abs(odd-even)/oe_err),cos1=float(co[1]),sin1=float(co[2]),cos2=float(co[3]),sin2=float(co[4]),harm_err=float(cerr),
           ls_peaks=[float(x) for x in pk],persec_depth=persec)
    res[t]=r; print(json.dumps({k:v for k,v in r.items() if k!='persec_depth'},indent=0)); 
    pd=np.array([x[1] for x in persec]); print('per-sector depth median %.5f std %.5f min %.5f max %.5f n %d'%(np.median(pd),np.std(pd),pd.min(),pd.max(),len(pd)))
    np.savez(f'fold_{t}.npz',c=c,med=med,err=err,P=P,t0=t0)
json.dump(res,open('lcan.json','w'),indent=1)
