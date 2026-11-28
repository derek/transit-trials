# Our own aperture photometry from TESScut 15x15 cutouts (independent of SPOC/QLP and of the authors):
# circular aperture on the target's proper-motion-corrected position, radius 1.0-3.0 px chosen per sector by
# lowest 1-hour scatter; background = median of the faintest 40% of pixels > 4 px from the target.
# Then detrended exactly like prep.py. usage: tcphot.py <tic> -> data/lc_<tic>_tc.npz
import sys,os,glob,json; sys.path.insert(0,'/mnt/project-files/shared-data'); sys.path.insert(0,'.')
import numpy as np, lccache as lc
from astropy.io import fits; from astropy.wcs import WCS
from astropy.coordinates import SkyCoord; import astropy.units as u
from wotan import flatten
from cfg import STARS
tic=int(sys.argv[1]); ti=lc.tic_info(tic); g=lc.gaia_for_tic(tic)
RA,DE,PMRA,PMDE=float(g['ra']),float(g['dec']),float(g['pmra']),float(g['pmdec'])
sig=[s for s in STARS.values() if s['tic']==tic and s['T0'] is not None]
win=0.5 if tic==4206066 else 1.0
def mask(t):
    m=np.zeros(len(t),bool)
    for s in sig:
        x=(((t-s['T0'])/s['P']+0.5)%1-0.5)*s['P']; m|=np.abs(x)<0.9*s['dur']+0.02
    return m
O={k:[] for k in 't f sector cad bkg'.split()}; info={}
for sec,fn in sorted(lc.tesscut(tic,size=15).items()):
    h=fits.open(fn); d=h[1].data; w=WCS(h[2].header)
    t=d['TIME']; F=d['FLUX'].astype(float); B=d['FLUX_BKG'].astype(float) if 'FLUX_BKG' in d.names else 0
    q=(d['QUALITY']==0)&np.isfinite(t)&np.all(np.isfinite(F),axis=(1,2))
    t,F=t[q],F[q]
    yr=2016+(np.median(t)+2457000-2457389.0)/365.25; dt=yr-2016
    c=SkyCoord((RA+PMRA*dt/3.6e6/np.cos(np.radians(DE)))*u.deg,(DE+PMDE*dt/3.6e6)*u.deg)
    px,py=[float(v) for v in w.world_to_pixel(c)]
    yy,xx=np.mgrid[:F.shape[1],:F.shape[2]]; r=np.hypot(xx-px,yy-py)
    far=r>4; med=np.median(F,0); thr=np.percentile(med[far],40); bpx=far&(med<=thr)
    bk=np.median(F[:,bpx],axis=1)
    best=None
    for rad in [1.0,1.5,2.0,2.5,3.0]:
        ap=r<=rad; fl=(F[:,ap]-bk[:,None]).sum(1)
        ok=fl>0
        if ok.sum()<100: continue
        ff=fl/np.median(fl[ok]); mk=mask(t)
        tr=flatten(t,np.where(mk,np.nan,ff),method='biweight',window_length=win,return_trend=True,edge_cutoff=0)[1]
        good=np.isfinite(tr); tr=np.where(good,tr,np.interp(t,t[good],tr[good])); res=ff/tr
        cad=np.median(np.diff(t)); nb=max(1,int(round(1/24/cad))); m_=len(res)//nb*nb
        rb=res[:m_].reshape(-1,nb).mean(1); rb=rb[np.isfinite(rb)]; s1=1.4826*np.median(np.abs(rb-np.median(rb)))
        if best is None or s1<best[0]: best=(s1,rad,res,ok)
    s1,rad,res,ok=best
    info[int(sec)]=dict(radius_px=rad,hour_scatter_ppm=float(s1*1e6),n=int(len(t)))
    O['t'].append(t); O['f'].append(res); O['sector'].append(np.full(len(t),sec)); O['cad'].append(np.full(len(t),np.median(np.diff(t)))); O['bkg'].append(bk)
    print(sec,info[int(sec)],flush=True)
O={k:np.concatenate(v) for k,v in O.items()}
sd=1.4826*np.median(np.abs(O['f']-np.median(O['f']))); k=(np.abs(O['f']-1)<6*sd)&np.isfinite(O['f'])
k|=mask(O['t'])&np.isfinite(O['f'])&(np.abs(O['f']-1)<20*sd)
np.savez(os.path.expanduser(f'~/work/data/lc_{tic}_tc.npz'),**{a:b[k] for a,b in O.items()},col='tesscut-aperture')
json.dump(info,open(os.path.expanduser(f'~/work/out/tcphot_{tic}.json'),'w'),indent=1)
