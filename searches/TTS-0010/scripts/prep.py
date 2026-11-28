# Detrended light curves from the shared cache, with ALL claimed signals of the star masked during
# detrending (wotan biweight). usage: prep.py <tic>  -> ~/work/data/lc_<tic>_<src>.npz
import sys; sys.path.insert(0,'/mnt/project-files/shared-data'); sys.path.insert(0,'.')
import numpy as np, lccache as lc, os
from wotan import flatten
from cfg import STARS
tic=int(sys.argv[1]); sig=[s for s in STARS.values() if s['tic']==tic and s['T0'] is not None]
win=min(s['win'] for s in sig) if tic==4206066 else 1.0
os.makedirs(os.path.expanduser('~/work/data'),exist_ok=True)
def mask(t):
    m=np.zeros(len(t),bool)
    for s in sig:
        x=(((t-s['T0'])/s['P']+0.5)%1-0.5)*s['P']; m|=np.abs(x)<0.9*s['dur']+0.02
    return m
for src in sorted({x for s in sig for x in s['srcs']}):
    try: d=lc.lightcurve(tic,src)
    except Exception as e: print(src,'ERR',e); continue
    if not d.sectors: continue
    g=d.good(); col='pdcsap_flux' if src!='qlp' else 'sap_flux'
    t=np.asarray(g['time'],float); f=np.asarray(g[col],float); sec=np.asarray(g['sector'],int)
    bkg=np.asarray(g['sap_bkg'],float) if 'sap_bkg' in g else np.zeros_like(t)
    ok=np.isfinite(t)&np.isfinite(f)&(f>0); t,f,sec,bkg=t[ok],f[ok],sec[ok],bkg[ok]
    O={k:[] for k in 't f sector cad bkg'.split()}
    for s in np.unique(sec):
        m=sec==s; ts,fs=t[m],f[m]/np.nanmedian(f[m]); mk=mask(ts)
        tr=flatten(ts,np.where(mk,np.nan,fs),method='biweight',window_length=win,return_trend=True,edge_cutoff=0)[1]
        ok=np.isfinite(tr)
        if ok.sum()<20: continue
        tr=np.where(ok,tr,np.interp(ts,ts[ok],tr[ok])); r=fs/tr
        O['t'].append(ts); O['f'].append(r); O['sector'].append(np.full(len(ts),s)); O['cad'].append(np.full(len(ts),np.median(np.diff(ts)))); O['bkg'].append(bkg[m])
    O={k:np.concatenate(v) for k,v in O.items()}
    sd=1.4826*np.median(np.abs(O['f']-np.median(O['f']))); k=(np.abs(O['f']-1)<6*sd)&np.isfinite(O['f'])
    k|=mask(O['t'])&np.isfinite(O['f'])&(np.abs(O['f']-1)<20*sd)   # never clip inside a claimed transit
    np.savez(os.path.expanduser(f'~/work/data/lc_{tic}_{src}.npz'),**{a:b[k] for a,b in O.items()},fetched=str(d.meta.get('fetched_utc','')),col=col)
    print(tic,src,col,'points',k.sum(),'sectors',sorted(set(O['sector'][k].tolist())),'robust sd ppm %.0f'%(sd*1e6))
