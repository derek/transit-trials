# Null baseline for a targeted check: the same box search on the star's own light curve turned upside down
# (flux -> 2 - flux; flares were clipped both ways in prep). The claimed signal's search score must beat the
# best score the flipped light curve reaches at ANY period (process guide step 4, single-star version).
# Score = depth / (scatter of the same statistic at random phases), i.e. the vet.py SNR, on a period grid.
import sys,os,json; sys.path.insert(0,'.')
import numpy as np
from astropy.timeseries import BoxLeastSquares
from cfg import STARS
out={}
for tic,keys,pr,durs in [(402710280,['A'],(1.0,60.0),[0.06,0.1,0.15,0.22,0.3]),(4206066,['B','C'],(0.6,20.0),[0.03,0.05,0.08,0.12])]:
    z=np.load(os.path.expanduser(f'~/work/data/lc_{tic}_tc.npz')); t,f=z['t'],z['f']
    o=np.argsort(t); t,f=t[o],f[o]
    bw=10/1440; b=np.floor((t-t[0])/bw).astype(int); u,iv=np.unique(b,return_inverse=True); n=np.bincount(iv)
    tb=np.bincount(iv,t)/n; fb=np.bincount(iv,f)/n
    sd=1.4826*np.median(np.abs(fb-np.median(fb)))
    span=tb.max()-tb.min(); fr=np.exp(np.arange(np.log(1/pr[1]),np.log(1/pr[0]),min(durs)/span/3))
    periods=np.sort(1/fr)
    res={}
    for lab,ff in [('real',fb),('flipped',2-fb)]:
        bls=BoxLeastSquares(tb,ff,dy=np.full(len(tb),sd)); r=bls.power(periods,durs,objective='snr')
        p=r.power; res[lab]=dict(max=float(p.max()),P_at_max=float(periods[np.argmax(p)]),median=float(np.median(p)),p99_9=float(np.percentile(p,99.9)))
        for k in keys:
            S=STARS[k]; m=np.abs(periods/S['P']-1)<0.002
            if lab=='real': res[f'{k}_real_at_P']=float(p[m].max()) if m.any() else None
        # remove claimed signals and rescan real (for the 'next best' real peak)
    out[str(tic)]=res
    for k in keys: res[f'{k}_beats_null_max']=bool(res[f'{k}_real_at_P']>res['flipped']['max'])
    print(tic,json.dumps(res,indent=0))
json.dump(out,open(os.path.expanduser('~/work/out/nullbase.json'),'w'),indent=1)
