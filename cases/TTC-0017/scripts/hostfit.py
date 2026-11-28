# Which star hosts the dip? For each sector, fit the difference image with one PSF fixed at each
# Gaia star's position (positions tied to the measured out-of-transit target position) and sum chi2
# over sectors. Adapted from candidate2/scripts/hostfit.py. usage: hostfit.py <tag>
import numpy as np,json,pandas as pd,sys,os
from astropy.io import fits; from astropy.wcs import WCS
from astropy.coordinates import SkyCoord; import astropy.units as u
tag=sys.argv[1]
CUT=os.path.expanduser('~/.cache/lccache/tesscut/0279/tic279475441')
S=np.load(f'stack_{tag}.npy',allow_pickle=True); g=pd.read_csv('gaia_120.csv')
D={d['sector']:d for d in json.load(open(f'diffcen_{tag}.json'))}
cand=g[(g.sep<100)].copy().reset_index(drop=True)
def psf(xx,yy,x0,y0,s): return np.exp(-((xx-x0)**2+(yy-y0)**2)/(2*s*s))
tot=np.zeros(len(cand)); amp=[[] for _ in range(len(cand))]; null=0.0; used=[]
for sec,Dimg,E,O,px,py,ox,oy,yr in S:
    d=D[sec]
    if d['psf_sigma']>1.5 or d['oot_offset_from_gaia']>10: continue   # bad PSF fit or target not found
    used.append(int(sec))
    w=WCS(fits.open(f'{CUT}/s{sec:04d}_15x15.fits')[2].header); yy,xx=np.mgrid[:O.shape[0],:O.shape[1]]
    dt=yr-2016
    for i,r in cand.iterrows():
        c=SkyCoord((r.ra+np.nan_to_num(r.pmra)*dt/3.6e6/np.cos(np.radians(r.dec)))*u.deg,(r.dec+np.nan_to_num(r.pmdec)*dt/3.6e6)*u.deg)
        x,y=[float(v) for v in w.world_to_pixel(c)]; x+=ox-px; y+=oy-py
        M=np.vstack([psf(xx,yy,x,y,d['psf_sigma']).ravel(),np.ones(O.size)]).T/E.ravel()[:,None]
        b=Dimg.ravel()/E.ravel(); a,_,_,_=np.linalg.lstsq(M,b,rcond=None)
        tot[i]+=np.sum((b-M@a)**2); amp[i].append(a[0])
    null+=np.sum((Dimg/E-np.mean(Dimg/E))**2)
cand['chi2']=tot; cand['dchi2_vs_best']=cand.chi2-cand.chi2.min(); cand['dchi2_vs_nodip']=null-cand.chi2
cand['source_id']=cand.source_id.astype('int64').astype(str)
out=cand.sort_values('chi2')[['source_id','phot_g_mean_mag','dG','bp_rp','sep','pa','chi2','dchi2_vs_best','dchi2_vs_nodip']]
print('sectors used',len(used),used); print(out.head(15).to_string())
out.to_csv(f'hostfit_{tag}.csv',index=False); json.dump(dict(sectors_used=used),open(f'hostfit_{tag}_meta.json','w'))
