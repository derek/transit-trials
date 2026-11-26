# Per-sector difference image (out-of-transit minus in-transit) with per-pixel noise from the
# out-of-transit scatter; free-position PSF fit to the difference image and to the OOT image.
# Offset = diff position - OOT target position (cancels WCS errors). Combined over sectors.
import numpy as np,glob,json,sys
from astropy.io import fits; from astropy.wcs import WCS
from astropy.coordinates import SkyCoord; import astropy.units as u
from scipy.optimize import least_squares
from scipy.ndimage import median_filter
P,T0,D=6.201566,1325.5222667,1.866/24
RA,DE=108.022992,-79.471448; PMRA,PMDE=45.28,49.94
def psf(xx,yy,x0,y0,s): return np.exp(-((xx-x0)**2+(yy-y0)**2)/(2*s*s))
res=[]; stack=[]
for fn in sorted(glob.glob('cut/278139343_s*.fits'),key=lambda f:int(f.split('_s')[-1][:-5])):
    sec=int(fn.split('_s')[-1][:-5])
    h=fits.open(fn); d=h[1].data; w=WCS(h[2].header)
    t=d['TIME']; fl=d['FLUX'].astype(float); q=(d['QUALITY']==0)&np.isfinite(t)&np.all(np.isfinite(fl),axis=(1,2)); t=t[q]; fl=fl[q]
    x=(((t-T0)/P+0.5)%1-0.5)*P; ine=np.abs(x)<0.35*D; intr=np.abs(x)<0.7*D
    # detrend every pixel with transit-masked running median (0.5 d)
    cad=np.median(np.diff(t)); n=int(0.5/cad)|1; R=np.empty_like(fl)
    for seg in np.split(np.arange(len(t)),np.where(np.diff(t)>0.3)[0]+1):
        if len(seg)<n//2 or intr[seg].all(): R[seg]=np.nan; continue
        y=fl[seg].copy(); m=intr[seg]; tt=t[seg]
        y[m]=np.array([np.interp(tt[m],tt[~m],y[~m,i,j]) for i in range(y.shape[1]) for j in range(y.shape[2])]).T.reshape(m.sum(),y.shape[1],y.shape[2])
        R[seg]=fl[seg]-median_filter(y,size=(n,1,1),mode='nearest')
    g=np.all(np.isfinite(R),axis=(1,2)); oot=g&~intr; a=g&ine
    if a.sum()<3: continue
    Dimg=-R[a].mean(0); E=R[oot].std(0)/np.sqrt(a.sum())
    O=np.median(fl[oot],0); yy,xx=np.mgrid[:O.shape[0],:O.shape[1]]
    yr=2000+(np.median(t)+2457000-2451544.5)/365.25-0; dt=yr-2016
    tc=SkyCoord((RA+PMRA*dt/3.6e6/np.cos(np.radians(DE)))*u.deg,(DE+PMDE*dt/3.6e6)*u.deg)
    px,py=[float(v) for v in w.world_to_pixel(tc)]
    # OOT: fit target PSF locally (5x5 box around target) with free position
    box=(np.abs(xx-px)<=2.5)&(np.abs(yy-py)<=2.5)
    ro=least_squares(lambda p:((p[0]*psf(xx,yy,p[1],p[2],p[3])+p[4]-O)[box]),[O[box].max(),px,py,0.8,np.median(O)],bounds=([0,px-1.5,py-1.5,0.4,-np.inf],[np.inf,px+1.5,py+1.5,2,np.inf]))
    A0,ox,oy,s=ro.x[:4]
    rd=least_squares(lambda p:((p[0]*psf(xx,yy,p[1],p[2],s)+p[3]-Dimg)/E).ravel(),[Dimg[box].max(),ox,oy,0],bounds=([-np.inf,ox-3,oy-3,-np.inf],[np.inf,ox+3,oy+3,np.inf]))
    J=rd.jac; cov=np.linalg.pinv(J.T@J)*max(np.sum(rd.fun**2)/(rd.fun.size-4),1)
    # pixel offset -> sky offset (arcsec, E and N) via local WCS jacobian
    c0=w.pixel_to_world(ox,oy); c1=w.pixel_to_world(rd.x[1],rd.x[2])
    dE=(c1.ra.deg-c0.ra.deg)*np.cos(np.radians(DE))*3600; dN=(c1.dec.deg-c0.dec.deg)*3600
    sc=21.0; ex,ey=np.sqrt(cov[1,1])*sc,np.sqrt(cov[2,2])*sc
    depth=rd.x[0]/A0
    res.append(dict(sector=sec,ntr=int(len(np.unique(np.round((t[a]-T0)/P)))),depth=float(depth),depth_e=float(np.sqrt(cov[0,0])/A0),
                    dE=float(dE),dN=float(dN),err=float(np.hypot(ex,ey)/np.sqrt(2)),oot_offset_from_gaia=float(c0.separation(tc).arcsec),psf_sigma=float(s)))
    stack.append((sec,Dimg,E,O,px,py,ox,oy))
    print(res[-1],flush=True)
json.dump(res,open('diffcen.json','w'))
r=[x for x in res if x['err']<60]
w_=np.array([1/x['err']**2 for x in r]); dE=np.array([x['dE'] for x in r]); dN=np.array([x['dN'] for x in r])
mE=np.sum(w_*dE)/w_.sum(); mN=np.sum(w_*dN)/w_.sum(); e=1/np.sqrt(w_.sum())
chi=np.sum(w_*((dE-mE)**2+(dN-mN)**2))/(2*len(r)-2)
print('sectors used',len(r),'mean offset E %.1f N %.1f arcsec, +- %.1f (x sqrt(chi2r)=%.2f), total %.1f arcsec = %.1f sigma'%(mE,mN,e,np.sqrt(chi),np.hypot(mE,mN),np.hypot(mE,mN)/(e*max(1,np.sqrt(chi)))))
dd=np.array([x['depth'] for x in res]); de=np.array([x['depth_e'] for x in res]); ww=1/de**2
print('PSF-fit depth on difference image %.0f +- %.0f ppm'%(np.sum(ww*dd)/ww.sum()*1e6,1e6/np.sqrt(ww.sum())))
np.save('stack.npy',np.array(stack,dtype=object),allow_pickle=True)
