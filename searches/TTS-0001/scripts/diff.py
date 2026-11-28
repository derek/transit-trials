import pandas as pd, numpy as np, requests, zipfile, io, os, glob
from astropy.io import fits; from astropy.wcs import WCS
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from astropy.coordinates import SkyCoord; import astropy.units as u
v=pd.read_csv('vet.csv'); d=pd.read_csv('xm2.csv'); gv=pd.read_csv('gaia_vet.csv')
L=[64143376,53820968,47592912,52914861,96795845,96387897,96517332,65538814]
fig,axs=plt.subplots(2,4,figsize=(18,9)); axs=axs.ravel(); res=[]
for ax,tic in zip(axs,L):
    r=v[v.tic==tic].iloc[0]; x=d[d.tic==tic].iloc[0]
    fn=f'cut/{tic}_s33.fits'
    if not os.path.exists(fn):
        z=requests.get(f"https://mast.stsci.edu/tesscut/api/v0.1/astrocut?ra={x.ra}&dec={x.dec}&y=13&x=13&sector=33",timeout=300)
        zf=zipfile.ZipFile(io.BytesIO(z.content)); n=zf.namelist()[0]; open(fn,'wb').write(zf.read(n))
    h=fits.open(fn); dat=h[1].data; w=WCS(h[2].header)
    t=dat['TIME']; fl=dat['FLUX']; q=(dat['QUALITY']==0)&np.isfinite(t)&np.all(np.isfinite(fl),axis=(1,2))
    t=t[q]; fl=fl[q]
    ph=((t-r.t0)/r.P+0.5)%1-0.5
    hw=0.5*r.dur_h/24/r.P*0.6
    ine=np.abs(ph)<hw
    oot=(np.abs(ph)>2*hw)&(np.abs(ph)<5*hw)
    # local: also secondary
    D=np.median(fl[oot],0)-np.median(fl[ine],0)
    O=np.median(fl[oot],0)
    tx,ty=w.world_to_pixel(SkyCoord(x.ra*u.deg,x.dec*u.deg))
    # flux-weighted centroid of difference image within 3px of target
    yy,xx=np.mgrid[:D.shape[0],:D.shape[1]]
    m=(np.hypot(xx-tx,yy-ty)<3.5)&(D>0)
    cx=(D*xx)[m].sum()/D[m].sum(); cy=(D*yy)[m].sum()/D[m].sum()
    ox=(O*xx)[m].sum()/O[m].sum(); oy=(O*yy)[m].sum()/O[m].sum()
    off=np.hypot(cx-ox,cy-oy)*21
    pk=np.unravel_index(np.argmax(D),D.shape)
    res.append(dict(tic=tic,n_in=int(ine.sum()),diff_vs_oot_centroid_arcsec=off,peak_pix_dist_px=np.hypot(pk[1]-tx,pk[0]-ty)))
    ax.imshow(D,origin='lower',cmap='viridis'); ax.plot(tx,ty,'r+',ms=15)
    gx,gy=w.world_to_pixel(SkyCoord(x.ra*u.deg,x.dec*u.deg))
    ax.set_title(f"TIC {tic} diff image; offset {off:.1f}\"",fontsize=10)
plt.tight_layout(); plt.savefig('diff.png',dpi=55)
print(pd.DataFrame(res).to_string())
