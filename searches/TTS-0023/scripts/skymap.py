"""Stacked 'missing light' map on the sky for a periodic candidate: per-pixel (out - in) flux in every sector,
placed by sky offset from the target (so different camera orientations add up correctly)."""
import sys, json, numpy as np; sys.path.insert(0,'/mnt/project-files/shared-data'); sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
import lccache as lc, apdepth as A
from astropy.io import fits; from astropy.wcs import WCS
from scipy.ndimage import median_filter
def pixmaps(path,eph,g,win):
    with fits.open(path) as h:
        d=h[1].data; w=WCS(h[2].header); t=np.asarray(d['TIME'],float); fl=np.asarray(d['FLUX'],float); q=np.asarray(d['QUALITY'])
    ok=(q==0)&np.isfinite(t)&np.all(np.isfinite(fl),axis=(1,2)); t,fl=t[ok],fl[ok]
    if len(t)<100 or A.intr(t,eph,0.35).sum()<3: return None
    med=np.median(fl,axis=0)
    if np.median(med)<=0 or med.max()<200: return None
    faint=med<=np.percentile(med,25); fl=fl-np.median(fl[:,faint],axis=1)[:,None,None]
    ny,nx=med.shape; D=np.full((ny,nx),np.nan); E=np.full((ny,nx),np.nan)
    for j in range(ny):
        for i in range(nx):
            m=A.measure(t,fl[:,j,i],eph,win)
            if m and m[1]>0: D[j,i],E[j,i]=m[0],m[1]
    yr=2000+(np.median(t)+2457000-2451544.5)/365.25; dt=yr-2016.0
    ra=g['ra']+g['pmra']*dt/3.6e6/np.cos(np.radians(g['dec'])); dec=g['dec']+g['pmdec']*dt/3.6e6
    yy,xx=np.mgrid[:ny,:nx]; pra,pdec=w.pixel_to_world_values(xx,yy)
    dx=(pra-ra)*np.cos(np.radians(dec))*3600; dy=(pdec-dec)*3600
    return D,E,dx,dy
def stack(tic,eph,bin_as=21.0,half=5):
    g=lc.gaia_for_tic(tic); cuts=lc.tesscut(tic); win=max(0.75,4*eph['dur'])
    n=2*half+1; S=np.zeros((n,n)); W=np.zeros((n,n))
    for s,p in sorted(cuts.items()):
        r=pixmaps(p,eph,g,win)
        if r is None: continue
        D,E,dx,dy=r; ix=np.round(dx/bin_as).astype(int)+half; iy=np.round(dy/bin_as).astype(int)+half
        okm=np.isfinite(D)&(ix>=0)&(ix<n)&(iy>=0)&(iy<n)
        # sum of flux (not mean): each sky bin collects the missing light of the pixels that land in it
        np.add.at(S,(iy[okm],ix[okm]),D[okm]/E[okm]**2); np.add.at(W,(iy[okm],ix[okm]),1/E[okm]**2)
    return S/W,1/np.sqrt(W)
if __name__=='__main__':
    tic=235057120; eph=dict(kind='periodic',P=13.174281238060736,t0=3699.28528,dur=3.066/24)
    ctl=dict(eph); ctl['t0']=eph['t0']+0.5*eph['P']
    M,Em=stack(tic,eph); C,Ec=stack(tic,ctl)
    np.savez('skymap_235057120.npz',M=M,Em=Em,C=C,Ec=Ec)
    np.set_printoptions(linewidth=220,precision=1,suppress=True)
    print('REAL  z-map (mean missing light per pixel / error), east right? (dx increasing to the right = east), north up printed bottom row first reversed'); print((M/Em)[::-1])
    print('CONTROL z-map'); print((C/Ec)[::-1])
    print('REAL mean e/s per pixel x100'); print((M*100)[::-1].round(0))
    nb=A.gaia_nb(tic,[(4768586125849189760,'G15.9@60'),(4768586160208927872,'G12.9@44'),(4768586155913611008,'G18.9@43')])
    c=lc.gaia_cone(tic,radius_arcsec=120); gt=lc.gaia_for_tic(tic)
    for r in c[(c.sep_arcsec>20)&(c.sep_arcsec<110)&(c.phot_g_mean_mag<19)].itertuples():
        ddx=(r.ra-gt['ra'])*np.cos(np.radians(gt['dec']))*3600; ddy=(r.dec-gt['dec'])*3600
        print('star G%.1f sep %.0f" at dx %+.0f dy %+.0f arcsec -> bin (col %+d,row %+d)'%(r.phot_g_mean_mag,r.sep_arcsec,ddx,ddy,round(ddx/21),round(ddy/21)))
