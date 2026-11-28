# Which star hosts the dip? For each sector, fit the difference image with a single PSF fixed at
# each candidate Gaia position (positions tied to the measured OOT target position), sum chi2.
import numpy as np,json,pandas as pd
from astropy.io import fits; from astropy.wcs import WCS
from astropy.coordinates import SkyCoord; import astropy.units as u
S=np.load('stack_inj.npy',allow_pickle=True); g=pd.DataFrame(json.load(open('pix_278139343.json'))['gaia'])
D=json.load(open('diffcen.json')); sig={d['sector']:d['psf_sigma'] for d in D}
cand=g[(g.sep<60)].copy().reset_index(drop=True); cand['source_id']=cand.index
def psf(xx,yy,x0,y0,s): return np.exp(-((xx-x0)**2+(yy-y0)**2)/(2*s*s))
tot={sid:0.0 for sid in cand.source_id}; amp={sid:[] for sid in cand.source_id}; null=0.0
for sec,Dimg,E,O,px,py,ox,oy in S:
    if sig[sec]>1.5: continue
    w=WCS(fits.open(f'cut/278139343_s{sec}.fits')[2].header); yy,xx=np.mgrid[:O.shape[0],:O.shape[1]]
    dt=(2018.6 if sec<14 else 2020.6 if sec<40 else 2023.3 if sec<70 else 2025.3)-2016
    for _,r in cand.iterrows():
        c=SkyCoord((r.ra+np.nan_to_num(r.pmra)*dt/3.6e6/np.cos(np.radians(r.dec)))*u.deg,(r.dec+np.nan_to_num(r.pmdec)*dt/3.6e6)*u.deg)
        x,y=[float(v) for v in w.world_to_pixel(c)]; x+=ox-px; y+=oy-py
        M=np.vstack([psf(xx,yy,x,y,sig[sec]).ravel(),np.ones(O.size)]).T/E.ravel()[:,None]
        b=Dimg.ravel()/E.ravel(); a,res,_,_=np.linalg.lstsq(M,b,rcond=None)
        tot[r.source_id]+=np.sum((b-M@a)**2); amp[r.source_id].append(a[0])
    null+=np.sum((Dimg/E-np.mean(Dimg/E))**2)
cand['chi2']=cand.source_id.map(tot); cand['dchi2_vs_best']=cand.chi2-cand.chi2.min(); cand['dchi2_vs_nodip']=null-cand.chi2
cand['gaia_id']=g[(g.sep<60)].source_id.astype('int64').astype(str).values
print(cand.sort_values('chi2')[['gaia_id','g','bp_rp','sep','chi2','dchi2_vs_best','dchi2_vs_nodip']].to_string())
cand.sort_values('chi2').to_csv('hostfit_injected_control.csv',index=False)
