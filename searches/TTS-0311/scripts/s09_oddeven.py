"""Cheap checks on the Gaia-period match TIC 408249197: odd/even depth, depth per sector, secondary at phase 0.5, ephemeris from the search peak."""
import json, numpy as np, pandas as pd
from transit import data
import pandas as pd
M=pd.read_csv('matches.csv'); m=M[(M.tic==408249197)&(~M.invert)].sort_values('sde',ascending=False).iloc[0]
P,t0,dur=m.P,m.t0,m.dur_h/24
L=data.load(408249197)
print(type(L), (L.keys() if hasattr(L,'keys') else ''))
t=np.asarray(L['t'],float); f=np.asarray(L['f'],float); q=np.asarray(L['q']); s=np.asarray(L['s'])
ok=np.isfinite(t)&np.isfinite(f)&(q==0); t,f,s=t[ok],f[ok],s[ok]
# flatten: running median 1 d
from scipy.ndimage import median_filter
f=f/np.nanmedian(f)
def stat(mask_in, ph_center=0.0):
    pass
n=np.round((t-t0)/P); ph=(t-t0)-n*P
intr=np.abs(ph)<dur/2*0.8
oot=(np.abs(ph)>dur)&(np.abs(ph)<3*dur)
def depth(sel):
    a=sel&intr; b=sel&oot
    if a.sum()<5 or b.sum()<5: return np.nan,np.nan,int(a.sum())
    d=np.median(f[b])-np.mean(f[a]); e=np.std(f[b])/np.sqrt(a.sum()); return d,e,int(a.sum())
print('P,t0,dur_h',P,t0,dur*24)
print('all',depth(np.ones(len(t),bool)))
print('odd',depth(n%2==1)); print('even',depth(n%2==0))
for sec in np.unique(s): print('sector',sec,depth(s==sec))
# secondary near phase 0.5 and anywhere: depth in 0.5 phase window
ph2=((t-t0)/P)%1
w=np.abs(ph2-0.5)<dur/P/2*0.8; wo=(np.abs(ph2-0.5)>dur/P)&(np.abs(ph2-0.5)<3*dur/P)
print('secondary phase0.5 depth',np.median(f[wo])-np.mean(f[w]), np.std(f[wo])/np.sqrt(w.sum()), int(w.sum()))
print('transits covered',len(np.unique(n[intr])), 'sectors',np.unique(s))
