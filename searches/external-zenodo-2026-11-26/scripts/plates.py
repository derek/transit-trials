# Archival plates (DSS, STScI): oldest available plate per star. How far has the star moved between the plate
# epoch and the TESS transits? If the move exceeds ~2x the plate seeing (~3"), the TESS-era position is checked
# for a background star with a point-symmetric subtraction of the old star image.
import sys,os,json; sys.path.insert(0,'/mnt/project-files/shared-data')
import numpy as np, requests, lccache as lc
from astropy.io import fits; from astropy.wcs import WCS; from astropy.time import Time
from scipy.ndimage import map_coordinates
import warnings; warnings.filterwarnings('ignore')
out={}
for tic,survs,yrs in [(402710280,['poss1_blue','poss2ukstu_blue','poss2ukstu_red','poss2ukstu_ir'],[2021.5,2025.5,2026.1]),(4206066,['poss1_red','poss1_blue','poss2ukstu_red'],[2018.9,2020.9,2025.9])]:
    g=lc.gaia_for_tic(tic); ra,de,pmra,pmde=float(g['ra']),float(g['dec']),float(g['pmra']),float(g['pmdec']); c0=np.cos(np.radians(de)); r={}
    for sv in survs:
        fn=os.path.expanduser(f'~/work/dss/{tic}_{sv}.fits')
        if not os.path.exists(fn):
            q=requests.get('https://archive.stsci.edu/cgi-bin/dss_search',params=dict(v=sv,r=ra,d=de,e='J2000',h=3,w=3,f='fits',c='none'),timeout=300)
            if q.status_code!=200 or q.content[:6]!=b'SIMPLE': r[sv]=dict(error=f'HTTP {q.status_code}'); continue
            open(fn,'wb').write(q.content)
        h=fits.open(fn)[0]; img=h.data.astype(float); w=WCS(h.header)
        try: yr=Time(h.header['DATE-OBS'][:10]).jyear
        except Exception: yr=float('nan')
        def pos(year):
            dt=year-2016; return [float(v) for v in w.all_world2pix(ra+pmra*dt/3.6e6/c0,de+pmde*dt/3.6e6,0)]
        sky=np.median(img); sd=1.4826*np.median(np.abs(img-sky)); yy,xx=np.mgrid[:img.shape[0],:img.shape[1]]
        x0,y0=pos(yr)
        for _ in range(3):
            m=(np.abs(xx-x0)<=3)&(np.abs(yy-y0)<=3); v=np.clip(img[m]-sky,0,None); x0,y0=(v*xx[m]).sum()/v.sum(),(v*yy[m]).sum()/v.sum()
        off=np.array([x0,y0])-np.array(pos(yr))
        rot=map_coordinates(img,[2*y0-yy,2*x0-xx],order=1,mode='nearest'); diff=img-rot
        pix=abs(h.header.get('PLTSCALE',67.2)*h.header.get('XPIXELSZ',25)/1000)
        moves=[]
        for y2 in yrs:
            x2,yy2=np.array(pos(y2))+off; sep=np.hypot(x2-x0,yy2-y0)*pix
            a=np.hypot(xx-x2,yy-yy2)<2.0; f=diff[a].sum()
            th=np.arctan2(yy2-y0,x2-x0); rr=np.hypot(x2-x0,yy2-y0)
            ctrl=[diff[np.hypot(xx-(x0+rr*np.cos(th+t)),yy-(y0+rr*np.sin(th+t)))<2.0].sum() for t in np.radians([60,90,120,240,270,300])]
            moves.append(dict(year=y2,sep_arcsec=float(sep),residual=float(f),control_sd=float(np.std(ctrl)),sigma=float(f/np.std(ctrl)) if np.std(ctrl)>0 else None))
        r[sv]=dict(epoch=float(yr),pix_arcsec=float(pix),moves=moves)
        print(tic,sv,'epoch %.1f'%yr,[(m['year'],round(m['sep_arcsec'],1),round(m['sigma'],1) if m['sigma'] else None) for m in moves])
    out[str(tic)]=r
json.dump(out,open(os.path.expanduser('~/work/out/plates.json'),'w'),indent=1)
