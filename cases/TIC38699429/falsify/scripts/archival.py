import numpy as np, pandas as pd, sys
from astropy.io import fits; from astropy.wcs import WCS
from astropy.time import Time
from scipy.ndimage import gaussian_filter, map_coordinates
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
import warnings; warnings.filterwarnings('ignore')
g=pd.read_csv('gaia_field.csv'); c=np.cos(np.radians(g.dec[0]))
def pos(year,i=None):
    dt=year-2016.0; ra=g.ra+np.nan_to_num(g.pmra)*dt/3.6e6/c; de=g.dec+np.nan_to_num(g.pmdec)*dt/3.6e6
    return ra.values,de.values
fig,axs=plt.subplots(1,3,figsize=(15,5.4))
for ax,(fn,lab) in zip(axs,[('dss/poss2ukstu_blue.fits','SERC-J blue'),('dss/poss2ukstu_red.fits','AAO red'),('dss/poss2ukstu_ir.fits','SERC-I near-infrared')]):
    h=fits.open(fn)[0]; img=h.data.astype(float); w=WCS(h.header); yr=Time(h.header['DATE-OBS'][:10]).jyear
    ra,de=pos(yr); x,y=w.all_world2pix(ra,de,0)
    sky=np.median(img); sd=1.4826*np.median(np.abs(img-sky))
    # refine astrometry using Gaia stars 15<G<19 : centroid in 5px box
    dxs=[];dys=[]
    yy,xx=np.mgrid[:img.shape[0],:img.shape[1]]
    def cen(x0,y0,r=3):
        m=(np.abs(xx-x0)<=r)&(np.abs(yy-y0)<=r); v=np.clip(img[m]-sky,0,None)
        if v.sum()<=0: return np.nan,np.nan,0
        return (v*xx[m]).sum()/v.sum(),(v*yy[m]).sum()/v.sum(),v.sum()
    for i in range(1,len(g)):
        if 14.5<g.phot_g_mean_mag[i]<18.5 and 5<x[i]<img.shape[1]-5 and 5<y[i]<img.shape[0]-5:
            cx,cy,fl=cen(x[i],y[i]); 
            if fl>20*sd: dxs.append(cx-x[i]); dys.append(cy-y[i])
    dx,dy=np.median(dxs),np.median(dys); x=x+dx; y=y+dy
    ps=abs(h.header['PLTSCALE']*h.header['XPIXELSZ']/1000.)
    print(f'{lab}: epoch {yr:.2f} pixscale {ps:.2f}" astrometric shift {dx*ps:.2f},{dy*ps:.2f}" (n={len(dxs)}, scatter {np.std(dxs)*ps:.2f}") sky sd {sd:.0f}')
    # aperture photometry (r = 2.2") of Gaia stars to calibrate; and along TESS-era track
    rap=2.2/ps
    def ap(x0,y0):
        r=np.hypot(xx-x0,yy-y0); a=r<rap; b=(r>4*rap)&(r<6*rap)
        return (img[a]-np.median(img[b])).sum(), a.sum()
    cal=[]
    for i in range(len(g)):
        if 5<x[i]<img.shape[1]-5 and 5<y[i]<img.shape[0]-5:
            f,n=ap(x[i],y[i]); cal.append((i,g.phot_g_mean_mag[i],g.phot_rp_mean_mag[i],g.phot_bp_mean_mag[i],f/(sd*np.sqrt(n))))
    cal=np.array(cal)
    print('  faint Gaia stars: idx G RP BP  S/N(aperture)'); 
    for r in cal[np.argsort(cal[:,2])]:
        if r[2]>17.8 or r[0]<3: print('   %2d G=%.2f RP=%.2f BP=%.2f  S/N=%.1f  sep=%.0f"'%(r[0],r[1],r[2],r[3],r[4],g.sep[int(r[0])]))
    # track positions 2018.6 .. 2026.0 for target
    c0=np.cos(np.radians(g.dec[0]))
    for yr2 in [2018.6,2020.8,2023.5,2026.0]:
        dt=yr2-yr; xr,yd=w.all_world2pix(ra[0]+g.pmra[0]*dt/3.6e6/c0,de[0]+g.pmdec[0]*dt/3.6e6,0); xr=float(xr)+dx; yd=float(yd)+dy
        f,n=ap(xr,yd); print('  target position in %.1f: %.1f" from plate-epoch star; aperture S/N there = %.1f; peak pixel S/N %.1f'%(yr2,np.hypot(xr-x[0],yd-y[0])*ps,f/(sd*np.sqrt(n)),(img[int(round(yd)),int(round(xr))]-sky)/sd))
    # empty-sky apertures S/N distribution for reference
    rng=np.random.default_rng(1); v=[ap(rng.uniform(10,img.shape[1]-10),rng.uniform(10,img.shape[0]-10))[0] for _ in range(400)]
    v=np.array(v)/(sd*np.sqrt(np.pi*rap**2)); print('  random apertures S/N: median %.1f, 16-84%% %.1f..%.1f'%(np.median(v),*np.percentile(v,[16,84])))
    # figure: 40" zoom
    hw=20/ps; ax.imshow(img,origin='lower',cmap='gray_r',vmin=sky-2*sd,vmax=sky+15*sd)
    dt1,dt2=2018.6-yr,2026.0-yr
    xa,ya=w.all_world2pix(ra[0]+g.pmra[0]*dt1/3.6e6/c0,de[0]+g.pmdec[0]*dt1/3.6e6,0); xb,yb=w.all_world2pix(ra[0]+g.pmra[0]*dt2/3.6e6/c0,de[0]+g.pmdec[0]*dt2/3.6e6,0)
    ax.plot([xa+dx,xb+dx],[ya+dy,yb+dy],'-',color='#d62728',lw=3,label='where the star sat during TESS (2018-2026)')
    ax.plot(x[0],y[0],'o',mfc='none',mec='#1f77b4',ms=18,mew=1.5,label='the star when the photo was taken')
    ax.plot(x[1],y[1],'s',mfc='none',mec='#2ca02c',ms=16,mew=1.5,label='faint neighbour 14" away')
    ax.set_xlim(x[0]-hw,x[0]+hw); ax.set_ylim(y[0]-hw,y[0]+hw); ax.set_title(f'{lab}, {int(yr)}',fontsize=10); ax.set_xticks([]); ax.set_yticks([])
    if ax is axs[0]: ax.legend(loc='lower left',fontsize=8,framealpha=0.9)
fig.suptitle('Old sky-survey photographs: the patch of sky the star later moved into was empty (each panel 40 arcsec across, north roughly up)',fontsize=11)
fig.tight_layout(rect=(0,0,1,0.94)); fig.savefig('archival.png',dpi=130)
