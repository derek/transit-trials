import numpy as np, pandas as pd
from astropy.io import fits; from astropy.wcs import WCS; from astropy.time import Time
from scipy.ndimage import map_coordinates
import warnings; warnings.filterwarnings('ignore')
g=pd.read_csv('gaia_field.csv'); c0=np.cos(np.radians(g.dec[0]))
for fn,lab in [('dss/poss2ukstu_red.fits','AAO red 1997'),('dss/poss2ukstu_ir.fits','SERC-I 1999')]:
    h=fits.open(fn)[0]; img=h.data.astype(float); w=WCS(h.header); yr=Time(h.header['DATE-OBS'][:10]).jyear
    sky=np.median(img); sd=1.4826*np.median(np.abs(img-sky)); yy,xx=np.mgrid[:img.shape[0],:img.shape[1]]
    def P(i,year):
        dt=year-2016; return [float(v) for v in w.all_world2pix(g.ra[i]+np.nan_to_num(g.pmra[i])*dt/3.6e6/c0,g.dec[i]+np.nan_to_num(g.pmdec[i])*dt/3.6e6,0)]
    def cen(x0,y0,r=3):
        for _ in range(3):
            m=(np.abs(xx-x0)<=r)&(np.abs(yy-y0)<=r); v=np.clip(img[m]-sky,0,None); x0,y0=(v*xx[m]).sum()/v.sum(),(v*yy[m]).sum()/v.sum()
        return x0,y0
    xs,ys=cen(*P(0,yr)); xp,yp=P(0,yr); off=(xs-xp,ys-yp)
    rot=map_coordinates(img,[2*ys-yy,2*xs-xx],order=1,mode='nearest'); diff=img-rot   # point-symmetric subtraction
    rap=2.2
    def ap(im,x0,y0): 
        a=np.hypot(xx-x0,yy-y0)<rap; return im[a].sum(),a.sum()
    # calibrate: flux of N1 (RP 18.85) and N2 on the plain image
    f1=[ap(img-sky,*cen(*P(i,yr)))[0] for i in (1,2)]
    print(lab,'N1 flux %.0f N2 flux %.0f; noise per aperture (diff img) %.0f'%(f1[0],f1[1],sd*np.sqrt(2*np.pi*rap**2)))
    for y2 in [2018.6,2020.8,2023.5,2026.0]:
        x2,y2p=P(0,y2); x2+=off[0]; y2p+=off[1]; f,n=ap(diff,x2,y2p)
        # empirical noise: same radius, other position angles on diff image
        r=np.hypot(x2-xs,y2p-ys); th0=np.arctan2(y2p-ys,x2-xs); vals=[ap(diff,xs+r*np.cos(th0+a),ys+r*np.sin(th0+a))[0] for a in np.radians([60,90,120,240,270,300])]
        print('  %.1f: sep %.1f"  residual flux %.0f  (other angles: %s)  -> as fraction of N1: %.2f'%(y2,r*1.01,f,' '.join('%.0f'%v for v in vals),f/f1[0]))
