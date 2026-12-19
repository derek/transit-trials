"""Box photometry of Veil on SPHEREx DR1 cutouts -> flux vs wavelength and time. Rough: 5x5 pixel box (31 arcsec), local sky from an annulus, no aperture correction."""
import glob, numpy as np, warnings, csv
from astropy.io import fits
from astropy.wcs import WCS
from astropy.wcs.utils import proj_plane_pixel_area
warnings.simplefilter('ignore')
RA,DEC=156.44496768,27.05452388
out=[]
for f in sorted(glob.glob('spx/*_D*.fits')):
    try:
        h=fits.open(f); hd=h['IMAGE'].header; im=h['IMAGE'].data-h['ZODI'].data; var=h['VARIANCE'].data
        w=WCS(hd); x,y=[float(v) for v in w.all_world2pix(RA,DEC,0)]
        ny,nx=im.shape
        if not (8<=x<nx-8 and 8<=y<ny-8): out.append(dict(file=f,ok=0,why='edge')); continue
        xi,yi=int(round(x)),int(round(y))
        yy,xx=np.mgrid[:ny,:nx]; r=np.hypot(xx-x,yy-y)
        sky=im[(r>5)&(r<8.5)]; sky=sky[np.isfinite(sky)]
        bg=np.median(sky); sd=1.4826*np.median(abs(sky-bg))
        box=(abs(xx-xi)<=2)&(abs(yy-yi)<=2)
        if not np.isfinite(im[box]).all(): out.append(dict(file=f,ok=0,why='nan')); continue
        area=proj_plane_pixel_area(w)*(np.pi/180)**2
        flux=(im[box]-bg).sum()*area*1e9     # MJy/sr * sr -> mJy
        err=sd*np.sqrt(box.sum())*area*1e9
        lam=WCS(hd,fobj=h,key='W').pixel_to_world(x,y)
        out.append(dict(file=f.split('/')[-1],ok=1,mjd=round(hd['MJD-AVG'],4),det=hd['DETECTOR'],lam_um=round(float(lam[0].value),4),bw_um=round(float(lam[1].value),4),flux_mjy=round(float(flux),4),err_mjy=round(float(err),4),flag_centre=int(h['FLAGS'].data[yi,xi])))
    except Exception as e: out.append(dict(file=f,ok=0,why=repr(e)[:80]))
good=[o for o in out if o['ok']]
print(len(out),'images',len(good),'measured; failures:',[o.get('why') for o in out if not o['ok']][:8])
w=csv.DictWriter(open('spherex_phot.csv','w',newline=''),fieldnames=list(good[0])); w.writeheader(); w.writerows(good)
g=sorted(good,key=lambda o:o['lam_um'])
lam=np.array([o['lam_um'] for o in g]); fl=np.array([o['flux_mjy'] for o in g]); er=np.array([o['err_mjy'] for o in g]); mjd=np.array([o['mjd'] for o in g])
print('MJD groups:',sorted(set(np.round(mjd/10)*10)))
edges=np.r_[0.75,0.9,1.05,1.2,1.4,1.6,1.8,2.0,2.2,2.42,2.7,3.0,3.3,3.6,3.82,4.1,4.42,4.7,5.01]
print(' lam   n  median_mJy  scatter  typ_err')
for a,b in zip(edges[:-1],edges[1:]):
    m=(lam>=a)&(lam<b)
    if m.sum(): print(f'{(a+b)/2:5.2f} {m.sum():3d}  {np.median(fl[m]):8.3f}  {np.std(fl[m]):7.3f}  {np.median(er[m]):7.3f}')
