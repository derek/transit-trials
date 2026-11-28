# Which star hosts the dip? For each sector, fit the difference image with one PSF fixed at each Gaia star's
# position (tied to the measured out-of-transit target position) and sum chi2 over sectors.
# Adapted from toi-revet/TIC279475441/scripts/hostfit.py. usage: hostfit.py <tag>
import sys,os,json; import numpy as np,pandas as pd
from astropy.io import fits; from astropy.wcs import WCS
from astropy.coordinates import SkyCoord; import astropy.units as u
tag=sys.argv[1]; key=tag.split('_')[0]
sys.path.insert(0,'.'); from cfg import STARS; tic=STARS[key]['tic']
S=np.load(os.path.expanduser(f'~/work/out/stack_{tag}.npy'),allow_pickle=True)
g=pd.read_csv(os.path.expanduser(f'~/work/out/gaia_120_{tic}.csv'))
D={d['sector']:d for d in json.load(open(os.path.expanduser(f'~/work/out/diffcen_{tag}.json')))}
lim=-2.5*np.log10(STARS[key]['depth'])+0.5
cand=g[(g.sep_arcsec<100)&((g.dG<lim)|(g.sep_arcsec<0.5))].copy().reset_index(drop=True)
def psf(xx,yy,x0,y0,s): return np.exp(-((xx-x0)**2+(yy-y0)**2)/(2*s*s))
tot=np.zeros(len(cand)); null=0.0; used=[]; persec={}
for sec,Dimg,E,O,px,py,ox,oy,yr,fn in S:
    d=D[sec]
    if d['psf_sigma']>1.5 or d['oot_offset_from_gaia']>10: continue
    used.append(int(sec)); w=WCS(fits.open(fn)[2].header); yy,xx=np.mgrid[:O.shape[0],:O.shape[1]]; dt=yr-2016
    for i,r in cand.iterrows():
        c=SkyCoord((r.ra+np.nan_to_num(r.pmra)*dt/3.6e6/np.cos(np.radians(r.dec)))*u.deg,(r.dec+np.nan_to_num(r.pmdec)*dt/3.6e6)*u.deg)
        x,y=[float(v) for v in w.world_to_pixel(c)]; x+=ox-px; y+=oy-py
        M=np.vstack([psf(xx,yy,x,y,d['psf_sigma']).ravel(),np.ones(O.size)]).T/E.ravel()[:,None]
        b=Dimg.ravel()/E.ravel(); a=np.linalg.lstsq(M,b,rcond=None)[0]; c2=np.sum((b-M@a)**2); tot[i]+=c2; persec.setdefault(int(sec),{})[str(int(r.source_id))]=float(c2)
    null+=np.sum((Dimg/E-np.mean(Dimg/E))**2)
cand['chi2']=tot; cand['dchi2_vs_best']=cand.chi2-cand.chi2.min(); cand['dchi2_vs_nodip']=null-cand.chi2
cand['source_id']=cand.source_id.astype('int64').astype(str)
out=cand.sort_values('chi2')[['source_id','phot_g_mean_mag','dG','bp_rp','sep_arcsec','chi2','dchi2_vs_best','dchi2_vs_nodip']]
print(tag,'sectors used',used); print(out.head(6).to_string(index=False))
t0=out[out.sep_arcsec<0.5].iloc[0]; print('TARGET rank',int(np.where(out.sep_arcsec.values<0.5)[0][0])+1,'of',len(out),'dchi2_vs_best %.1f'%t0.dchi2_vs_best)
json.dump(persec,open(os.path.expanduser(f'~/work/out/hostfit_{tag}_persec.json'),'w'))
out.to_csv(os.path.expanduser(f'~/work/out/hostfit_{tag}.csv'),index=False)
