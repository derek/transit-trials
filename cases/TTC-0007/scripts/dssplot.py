import numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from astropy.io import fits; from astropy.wcs import WCS
from astropy.coordinates import SkyCoord; import astropy.units as u
from astropy.time import Time
ra0,de0,pmra,pmde=66.18978863408,-62.00845505446,159.640,15.867
def pos(year):
    dt=year-2016.0; return SkyCoord((ra0+pmra*dt/3.6e6/np.cos(np.radians(de0)))*u.deg,(de0+pmde*dt/3.6e6)*u.deg)
fig,ax=plt.subplots(1,3,figsize=(15,5.4))
for a,v in zip(ax,['poss2ukstu_blue','poss2ukstu_red','poss2ukstu_ir']):
    h=fits.open(f'dss/{v}.fits')[0]; w=WCS(h.header); d=h.data.astype(float)
    yr=Time(h.header['DATE-OBS'][:10]).decimalyear
    p_then=pos(yr); p_tess=pos(2021.5)
    x0,y0=w.world_to_pixel(p_then); x1,y1=w.world_to_pixel(p_tess)
    s=36 if d.shape[0]>100 else 20
    cx,cy=int(x1),int(y1); sub=d[cy-s:cy+s,cx-s:cx+s]
    a.imshow(sub,origin='lower',cmap='gray_r',vmin=np.percentile(sub,20),vmax=np.percentile(sub,99.7),extent=(cx-s-0.5,cx+s-0.5,cy-s-0.5,cy+s-0.5))
    a.plot(x0,y0,'o',mfc='none',mec='C0',ms=16,label=f'star in {yr:.0f}')
    a.plot(x1,y1,'o',mfc='none',mec='C3',ms=16,label='where the star is during TESS (2018-26)')
    sep=p_then.separation(p_tess).arcsec
    # photometry: flux in 1.5px radius at TESS position vs random sky positions
    yy,xx=np.mgrid[:d.shape[0],:d.shape[1]]
    def ap(x,y,r=1.5): m=np.hypot(xx-x,yy-y)<r; return d[m].sum()-np.median(d[(np.hypot(xx-x,yy-y)>5)&(np.hypot(xx-x,yy-y)<9)])*m.sum()
    f1=ap(x1,y1); f0=ap(x0,y0)
    rng=np.random.default_rng(0); sky=[ap(x1+dx,y1+dy) for dx,dy in rng.uniform(-25,25,(300,2)) if np.hypot(dx,dy)>8]
    print(v,h.header['DATE-OBS'][:10],'sep then->TESS pos %.1f"'%sep,'flux at TESS pos %.0f; star %.0f; sky scatter %.0f'%(f1,f0,np.std(sky)))
    a.set_title(f"{h.header['SURVEY']} {h.header['DATE-OBS'][:4]}"); a.legend(fontsize=8,loc='lower left')
plt.tight_layout(); plt.savefig('fig/38699429_archival.png',dpi=90)
