# Difference-image test for TOI-7871.01, adapted from candidate2/scripts/diffcen.py (run 2).
# Per sector: detrend every pixel (transit-masked running median, 0.5 d), difference image
# (out-of-transit minus in-transit) with per-pixel noise, then (a) free-position PSF fit -> offset of the
# dip from the target's own out-of-transit position, and (b) save the stack for hostfit.py.
# usage: diffcen.py <tag> [inject=none|target|nbr] [phase_shift]
#   inject=target / nbr: add a fake 1.5x-depth dip at phase_shift on the target / on the G=16.2 star 18.6" away
#   (Gaia DR3 5480434967561783040): the go-red/go-green controls for this test.
import numpy as np,glob,json,sys,os
from astropy.io import fits; from astropy.wcs import WCS
from astropy.coordinates import SkyCoord; import astropy.units as u
from scipy.optimize import least_squares
from scipy.ndimage import median_filter
tag=sys.argv[1]; inj=sys.argv[2] if len(sys.argv)>2 else 'none'; dph=float(sys.argv[3]) if len(sys.argv)>3 else 0.0
P=2.6812207710; T0=2460931.895775-2457000+dph*P; D=1.7/24
RA,DE=105.0760384088803,-59.32224896271537; PMRA,PMDE=0.319,7.190
NB=(105.0663,-59.3205)  # filled from gaia_120.csv below
import pandas as pd
gg=pd.read_csv('gaia_120.csv'); r_=gg[gg.source_id==5480434967561783040].iloc[0]; NB=(r_.ra,r_.dec); dGnb=r_.dG
CUT=os.path.expanduser('~/.cache/lccache/tesscut/0279/tic279475441')
def psf(xx,yy,x0,y0,s): return np.exp(-((xx-x0)**2+(yy-y0)**2)/(2*s*s))
res=[]; stack=[]
for fn in sorted(glob.glob(CUT+'/s*_15x15.fits')):
    sec=int(os.path.basename(fn)[1:5])
    h=fits.open(fn); d=h[1].data; w=WCS(h[2].header)
    t=d['TIME']; fl=d['FLUX'].astype(float); q=(d['QUALITY']==0)&np.isfinite(t)&np.all(np.isfinite(fl),axis=(1,2)); t=t[q]; fl=fl[q]
    if len(t)<200: continue
    yr=2000+(np.median(t)+2457000-2451544.5)/365.25; dt=yr-2016
    tc=SkyCoord((RA+PMRA*dt/3.6e6/np.cos(np.radians(DE)))*u.deg,(DE+PMDE*dt/3.6e6)*u.deg)
    px,py=[float(v) for v in w.world_to_pixel(tc)]
    O0=np.median(fl,0); yy,xx=np.mgrid[:O0.shape[0],:O0.shape[1]]
    x=(((t-T0)/P+0.5)%1-0.5)*P; ine=np.abs(x)<0.35*D; intr=np.abs(x)<0.8*D
    if inj!='none':
        box=(np.abs(xx-px)<=2.5)&(np.abs(yy-py)<=2.5)
        ro=least_squares(lambda p:((p[0]*psf(xx,yy,p[1],p[2],p[3])+p[4]-O0)[box]),[O0[box].max(),px,py,0.8,np.median(O0)],bounds=([0,px-1.5,py-1.5,0.4,-np.inf],[np.inf,px+1.5,py+1.5,2,np.inf]))
        A0,ox0,oy0,s0=ro.x[:4]
        if inj=='target': X,Y,dep=ox0,oy0,900e-6
        else:
            cn=SkyCoord(NB[0]*u.deg,NB[1]*u.deg); X,Y=[float(v) for v in w.world_to_pixel(cn)]; X+=ox0-px; Y+=oy0-py
            dep=900e-6*10**(0.4*dGnb)   # same lost flux as a 900 ppm dip on the target
        tri=np.clip(1-np.abs(x)/(0.5*D),0,1)>0   # box-shaped fake dip of duration D
        fl=fl.copy(); amp=dep*(A0 if inj=='target' else A0*10**(-0.4*dGnb))
        fl[tri]-=amp*psf(xx,yy,X,Y,s0)[None]
    cad=np.median(np.diff(t)); n=int(0.5/cad)|1; R=np.empty_like(fl)
    for seg in np.split(np.arange(len(t)),np.where(np.diff(t)>0.3)[0]+1):
        if len(seg)<n//2 or intr[seg].all(): R[seg]=np.nan; continue
        y=fl[seg].copy(); m=intr[seg]; tt=t[seg]
        if m.any():
            yf=y.reshape(len(seg),-1)
            for j in range(yf.shape[1]): yf[m,j]=np.interp(tt[m],tt[~m],yf[~m,j])
            y=yf.reshape(y.shape)
        R[seg]=fl[seg]-median_filter(y,size=(n,1,1),mode='nearest')
    g=np.all(np.isfinite(R),axis=(1,2)); oot=g&~intr; a=g&ine
    if a.sum()<3: continue
    Dimg=-R[a].mean(0); E=R[oot].std(0)/np.sqrt(a.sum())
    bad=~(np.isfinite(E)&(E>0)&np.isfinite(Dimg)); E[bad]=1e30; Dimg[bad]=0   # dead/edge pixels carry no weight
    O=np.median(fl[oot],0)
    box=(np.abs(xx-px)<=2.5)&(np.abs(yy-py)<=2.5)
    ro=least_squares(lambda p:((p[0]*psf(xx,yy,p[1],p[2],p[3])+p[4]-O)[box]),[O[box].max(),px,py,0.8,np.median(O)],bounds=([0,px-1.5,py-1.5,0.4,-np.inf],[np.inf,px+1.5,py+1.5,2,np.inf]))
    A0,ox,oy,s=ro.x[:4]
    rd=least_squares(lambda p:((p[0]*psf(xx,yy,p[1],p[2],s)+p[3]-Dimg)/E).ravel(),[max(Dimg[box].max(),1e-3),ox,oy,0],bounds=([-np.inf,ox-3,oy-3,-np.inf],[np.inf,ox+3,oy+3,np.inf]))
    J=rd.jac; cov=np.linalg.pinv(J.T@J)*max(np.sum(rd.fun**2)/(rd.fun.size-4),1)
    c0=w.pixel_to_world(ox,oy); c1=w.pixel_to_world(rd.x[1],rd.x[2])
    dE=(c1.ra.deg-c0.ra.deg)*np.cos(np.radians(DE))*3600; dN=(c1.dec.deg-c0.dec.deg)*3600
    sc=21.0; ex,ey=np.sqrt(cov[1,1])*sc,np.sqrt(cov[2,2])*sc
    res.append(dict(sector=sec,nin=int(a.sum()),depth=float(rd.x[0]/A0),depth_e=float(np.sqrt(cov[0,0])/A0),
                    dE=float(dE),dN=float(dN),err=float(np.hypot(ex,ey)/np.sqrt(2)),oot_offset_from_gaia=float(c0.separation(tc).arcsec),psf_sigma=float(s)))
    stack.append((sec,Dimg,E,O,px,py,ox,oy,yr))
    print(sec,{k:round(v,5) if isinstance(v,float) else v for k,v in res[-1].items()},flush=True)
json.dump(res,open(f'diffcen_{tag}.json','w'),indent=0)
r=[x for x in res if x['err']<60 and x['psf_sigma']<1.5]
w_=np.array([1/x['err']**2 for x in r]); dE=np.array([x['dE'] for x in r]); dN=np.array([x['dN'] for x in r])
mE=np.sum(w_*dE)/w_.sum(); mN=np.sum(w_*dN)/w_.sum(); e=1/np.sqrt(w_.sum())
chi=np.sum(w_*((dE-mE)**2+(dN-mN)**2))/(2*len(r)-2); ee=e*max(1,np.sqrt(chi))
summ=dict(tag=tag,inject=inj,phase_shift=dph,sectors_used=len(r),mean_dE=float(mE),mean_dN=float(mN),err=float(ee),chi2r=float(chi),
          offset=float(np.hypot(mE,mN)),offset_sigma=float(np.hypot(mE,mN)/ee))
dd=np.array([x['depth'] for x in res]); de=np.array([x['depth_e'] for x in res]); ww=1/de**2
summ['psf_depth_ppm']=float(np.sum(ww*dd)/ww.sum()*1e6); summ['psf_depth_err_ppm']=float(1e6/np.sqrt(ww.sum()))
print(json.dumps(summ)); json.dump(summ,open(f'diffcen_{tag}_summary.json','w'),indent=1)
np.save(f'stack_{tag}.npy',np.array(stack,dtype=object),allow_pickle=True)
