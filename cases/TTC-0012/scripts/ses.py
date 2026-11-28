# Single-event search: box matched filter over time at several durations, with noise measured
# empirically per sector and per duration (so red noise is included). Run with sign=+1 (dips) or
# sign=-1 (flux inverted: null baseline, any "event" there is noise/systematics by construction).
import numpy as np, warnings
from scipy.ndimage import median_filter
warnings.filterwarnings('ignore')
BIN=30/1440.
DUR_BINS=np.array([4,6,8,12,16,22,30])     # 2,3,4,6,8,11,15 h
WIN=2.0                                    # detrend window (d) ~ >=3x longest duration
def load(fn):
    z=np.load(fn); return {k:z[k] for k in z.files}
def binlc(L):
    """Bin good cadences to a uniform 30-min grid per sector (NaN where empty)."""
    out=[]
    for s in np.unique(L['s']):
        m=(L['s']==s); t=L['t'][m]; f=L['f'][m].astype(float); q=L['q'][m]
        g=(q==0)&np.isfinite(f)
        if g.sum()<100: continue
        t0=t.min(); n=int((t.max()-t0)/BIN)+1; k=((t-t0)/BIN).astype(int)
        sf=np.bincount(k[g],f[g],n); c=np.bincount(k[g],None,n)
        fb=np.where(c>0,sf/np.maximum(c,1),np.nan); tb=t0+(np.arange(n)+0.5)*BIN
        out.append((int(s),tb,fb,c))
    return out
def detrend(tb,fb):
    """Two-pass running median on the grid (NaN-aware via interpolation), dips clipped in pass 2."""
    g=np.isfinite(fb)
    if g.sum()<50: return fb*np.nan
    x=np.interp(tb,tb[g],fb[g]); n=int(WIN/BIN)|1
    m1=median_filter(x,n,mode='nearest'); r=x-m1; s=1.4826*np.nanmedian(np.abs(r[g]))
    y=x.copy(); bad=r<-3*s; y[bad]=m1[bad]
    m2=median_filter(y,n,mode='nearest'); o=fb/m2
    return o
def box(y,k,minfrac=0.7):
    """Mean of y over a sliding window of k bins (NaN-aware); NaN if coverage < minfrac."""
    g=np.isfinite(y); yy=np.where(g,y,0.)
    cs=np.concatenate([[0],np.cumsum(yy)]); cg=np.concatenate([[0],np.cumsum(g)])
    n=len(y); S=np.full(n,np.nan); C=np.zeros(n)
    h=k//2
    i0=np.arange(n)-h; i1=i0+k; ok=(i0>=0)&(i1<=n)
    S[ok]=(cs[i1[ok]]-cs[i0[ok]]); C[ok]=cg[i1[ok]]-cg[i0[ok]]
    D=np.where(C>=minfrac*k,S/np.maximum(C,1),np.nan); return D
def search(L,sign=1,thr=5.0,maxev=30):
    """Returns list of events (t, dur_h, depth, ses, sector) with SES>thr, best per 1-d window."""
    ev=[]
    for s,tb,fb,c in binlc(L):
        fl=detrend(tb,fb)
        y=sign*(1-fl)
        for k in DUR_BINS:
            D=box(y,k); g=np.isfinite(D)
            if g.sum()<50: continue
            sig=1.4826*np.median(np.abs(D[g]-np.median(D[g])))
            if not sig>0: continue
            z=D/sig
            idx=np.where(g&(z>thr))[0]
            for i in idx: ev.append((tb[i],k*BIN*24,D[i],z[i],s))
    if not ev: return []
    ev=sorted(ev,key=lambda e:-e[3]); keep=[]
    for e in ev:
        if all(abs(e[0]-k[0])>1.0 for k in keep): keep.append(e)
        if len(keep)>=maxev: break
    return keep
