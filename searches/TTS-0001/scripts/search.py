import glob, numpy as np, os, sys, warnings
from astropy.io import fits
from astropy.timeseries import BoxLeastSquares, LombScargle
from multiprocessing import Pool
warnings.filterwarnings('ignore')
files=sorted(glob.glob('lc/*.fits'))
bytic={}
for f in files:
    tic=int(os.path.basename(f).split('_')[4].split('-')[0]); bytic.setdefault(tic,[]).append(f)
def load(fs):
    T=[];F=[];hdr=None
    for f in fs:
        with fits.open(f) as h:
            d=h[1].data; hdr=h[0].header
            m=(d['QUALITY']==0)&np.isfinite(d['PDCSAP_FLUX'])&np.isfinite(d['TIME'])
            t=d['TIME'][m]; fl=d['PDCSAP_FLUX'][m]
            if len(fl)<100: continue
            fl=fl/np.nanmedian(fl); T.append(t); F.append(fl)
    if not T: return None,None,hdr
    return np.concatenate(T),np.concatenate(F),hdr
from scipy.ndimage import median_filter
def detrend(t,f,win=1.0):
    dt=np.median(np.diff(t)); n=int(win/dt)|1
    return f/median_filter(f,size=n,mode='nearest')
def binlc(t,f,b=1/48.):
    k=np.floor((t-t.min())/b).astype(int); u,inv,c=np.unique(k,return_inverse=True,return_counts=True)
    return np.bincount(inv,t)/c, np.bincount(inv,f)/c
def run(item):
    tic,fs=item
    try:
        t,f,h=load(fs)
        if t is None: return None
        o=np.argsort(t); t=t[o]; f=f[o]; t,f=binlc(t,f)
        tm=h.get('TESSMAG',np.nan); ra=h.get('RA_OBJ'); de=h.get('DEC_OBJ'); teff=h.get('TEFF')
        # LS on raw for rotational/pulsational variability
        ls=LombScargle(t,f); fr,pw=ls.autopower(minimum_frequency=1/20,maximum_frequency=24,samples_per_peak=5)
        k=np.argmax(pw); lsP=1/fr[k]; lsA=np.ptp(np.percentile(f,[5,95]))
        fd=detrend(t,f,1.0)
        noise=1.4826*np.median(np.abs(fd-np.median(fd)))
        bls=BoxLeastSquares(t,fd)
        periods=np.exp(np.linspace(np.log(0.3),np.log(25),8000))
        r=bls.power(periods,[0.04,0.08,0.15],objective='snr')
        j=np.argmax(r.power)
        P=r.period[j]; dep=r.depth[j]; t0=r.transit_time[j]; dur=r.duration[j]
        sde=(r.power[j]-np.mean(r.power))/np.std(r.power)
        st=bls.compute_stats(P,dur,t0)
        nobs=np.sum(np.isfinite(st['per_transit_count'])&(st['per_transit_count']>0))
        return dict(tic=tic,tmag=tm,ra=ra,dec=de,teff=teff,n=len(t),noise=noise,P=P,t0=t0,dur=dur,depth=dep,snr=r.depth_snr[j],sde=sde,
                    depth_odd=st['depth_odd'][0],depth_even=st['depth_even'][0],depth_half=st['depth_half'][0],ntr=nobs,lsP=lsP,lsPow=pw[k],lsA=lsA)
    except Exception as e:
        return dict(tic=tic,err=str(e))
if __name__=='__main__':
    items=list(bytic.items()); print(len(items),flush=True)
    import pandas as pd, time
    res=[]; t0=time.time()
    with Pool(os.cpu_count()) as p:
        for i,r in enumerate(p.imap_unordered(run,items,chunksize=2)):
            if r: res.append(r)
            if i%200==0:
                print(i,time.time()-t0,flush=True); pd.DataFrame(res).to_csv('bls.csv',index=False)
    pd.DataFrame(res).to_csv('bls.csv',index=False); print('done',flush=True)
