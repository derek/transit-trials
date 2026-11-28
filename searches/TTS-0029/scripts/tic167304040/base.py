import sys, numpy as np, pandas as pd
sys.path.insert(0,'/mnt/project-files/shared-data'); import lccache as lc
TIC=167304040; P0=5.819133; T00=1549.199829; SECOFF=0.432592
R='/home/user/transit-trial/searches/TTS-0002/stellar-retest-2026-11-26/data/'
def load(src, col):
    d=lc.lightcurve(TIC,src); g=d.good(); t=np.asarray(g['time'],float); f=np.asarray(g[col],float); s=np.asarray(g['sector'],int)
    ok=np.isfinite(t)&np.isfinite(f)&(f>0); return t[ok],f[ok],s[ok]
def ph(t,P=P0,T0=T00): return ((t-T0)/P+0.25)%1-0.25   # phase in [-0.25,0.75)
def norm_sector(t,f):
    """divide by a robust out-of-eclipse linear trend per orbit-ish chunk"""
    p=ph(t); oot=(np.abs(p)>0.03)&(np.abs(p-SECOFF)>0.035)
    out=np.full_like(f,np.nan)
    for seg in np.split(np.arange(len(t)), np.where(np.diff(t)>0.5)[0]+1):
        if oot[seg].sum()<20: continue
        # running median over 1.0 d of oot points, interpolated
        tt=t[seg][oot[seg]]; ff=f[seg][oot[seg]]
        bins=np.arange(tt.min(),tt.max()+0.5,0.5); idx=np.digitize(tt,bins)
        bx=[tt[idx==i].mean() for i in np.unique(idx) if (idx==i).sum()>=5]; by=[np.median(ff[idx==i]) for i in np.unique(idx) if (idx==i).sum()>=5]
        if len(bx)<2: continue
        out[seg]=f[seg]/np.interp(t[seg],bx,by)
    return out
