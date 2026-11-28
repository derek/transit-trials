import numpy as np, os, glob, warnings; warnings.filterwarnings('ignore')
from astropy.io import fits; from astropy.wcs import WCS
from astropy.coordinates import SkyCoord; import astropy.units as u
eph={'F':(53820968,103.678071,-28.948485,4.992027,2202.2618,0.10),
     'G':(96795845,105.054416,-31.383520,2.866535,2202.4940,0.08),
     'A':(64143368,106.425322,-27.285894,6.620050,2203.9768,0.13),
     'E':(65538814,108.318048,-29.532090,1.880819,2202.2457,0.10)}
for k,(tic,ra,dec,P,t0,dur) in eph.items():
    for fn in sorted(glob.glob(f'cut/{tic}_oos_s*.fits')):
        h=fits.open(fn); d=h[1].data; w=WCS(h[2].header)
        t=d['TIME']; fl=d['FLUX']; q=(d['QUALITY']==0)&np.isfinite(t)&np.all(np.isfinite(fl),axis=(1,2)); t=t[q]; fl=fl[q]
        ph=((t-t0)/P+0.5)%1-0.5; hw=0.3*dur/P
        ine=np.abs(ph)<hw; oot=(np.abs(ph)>1.5*dur/P)&(np.abs(ph)<3*dur/P)
        if ine.sum()<5: continue
        D=np.median(fl[oot],0)-np.median(fl[ine],0)
        # PSF-ish centroid: fit 2D gaussian quickly via moments around peak
        y0,x0=np.unravel_index(np.argmax(D),D.shape)
        if not(1<=y0<D.shape[0]-1 and 1<=x0<D.shape[1]-1): print(k,fn,'peak at edge'); continue
        sub=D[y0-1:y0+2,x0-1:x0+2]; sub=sub-min(0,sub.min()); yy,xx=np.mgrid[y0-1:y0+2,x0-1:x0+2]
        cx=(sub*xx).sum()/sub.sum(); cy=(sub*yy).sum()/sub.sum()
        tx,ty=w.world_to_pixel(SkyCoord(ra*u.deg,dec*u.deg))
        snr=D[y0,x0]/ (1.4826*np.median(np.abs(D-np.median(D))))
        print(f"{k} TIC{tic} {os.path.basename(fn)[-9:-5]}: diff centroid offset from target = {np.hypot(cx-tx,cy-ty)*21:.1f}\" (n_in={ine.sum()}, peak S/N~{snr:.0f})")
