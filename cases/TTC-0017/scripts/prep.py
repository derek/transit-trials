# Build detrended light curves for TOI-7871.01 (TIC 279475441) from the shared cache.
# QLP (det/kspsap flux, all 41 sectors) and TESS-SPOC (PDCSAP, 25 sectors). Transits masked
# during detrending (wotan biweight, 0.75 d window). Writes lc_<src>.npz to the cwd (local disk).
import sys; sys.path.insert(0,'/mnt/project-files/shared-data')
import numpy as np, lccache as lc
from wotan import flatten
TIC=279475441; P=2.6812207710; T0=2460931.895775-2457000; DUR=1.449/24
def build(src):
    d=lc.lightcurve(TIC,src); g=d.good()
    t=np.asarray(g['time'],float); sec=np.asarray(g['sector'],int)
    f=np.asarray(g['pdcsap_flux' if src=='tess-spoc' else 'sap_flux'],float)
    ok=np.isfinite(t)&np.isfinite(f)&(f>0); t,f,sec=t[ok],f[ok],sec[ok]
    out_t,out_f,out_s,out_c=[],[],[],[]
    for s in np.unique(sec):
        m=sec==s; ts,fs=t[m],f[m]/np.nanmedian(f[m])
        x=(((ts-T0)/P+0.5)%1-0.5)*P; intr=np.abs(x)<1.5*max(DUR,0.1)
        fl=flatten(ts,np.where(intr,np.nan,fs),method='biweight',window_length=0.75,return_trend=True)[1]
        # the trend is NaN where transits were masked: interpolate it across each mask
        ok=np.isfinite(fl)
        if ok.sum()<10: continue
        fl=np.where(ok,fl,np.interp(ts,ts[ok],fl[ok]))
        r=fs/fl; good=np.isfinite(r)
        cad=np.median(np.diff(ts))
        out_t.append(ts[good]); out_f.append(r[good]); out_s.append(np.full(good.sum(),s)); out_c.append(np.full(good.sum(),cad))
    t=np.concatenate(out_t); f=np.concatenate(out_f); s=np.concatenate(out_s); c=np.concatenate(out_c)
    sd=1.4826*np.median(np.abs(f-np.median(f))); k=np.abs(f-1)<6*sd
    np.savez(f'lc_{src}.npz',t=t[k],f=f[k],sector=s[k],cad=c[k],fetched=d.meta.get('fetched_utc',''))
    print(src,'points',k.sum(),'sectors',len(np.unique(s)),'robust sd ppm %.0f'%(sd*1e6))
for src in ['qlp','tess-spoc']: build(src)
