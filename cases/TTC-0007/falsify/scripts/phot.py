import numpy as np, json, sys
sys.path.insert(0,'scripts'); from common import *
from astropy.coordinates import SkyCoord; import astropy.units as u
g=gaia(); secs=[s[0] for s in json.load(open('sectors.json'))]
rows={k:[] for k in 't f1 f3 f5 bkg q s cx cy'.split()}
for s in secs:
    t,fl,q,w,hd=load(s)
    yr=2000+(np.median(t)+2457000-2451545)/365.25
    ra,de=pos_at(g,yr); px,py=w.world_to_pixel(SkyCoord(ra*u.deg,de*u.deg))
    ny,nx=fl.shape[1:]; yy,xx=np.mgrid[:ny,:nx]
    # background mask: pixels >2.5px from any Gaia star with G<19 and far from target
    bm=np.ones((ny,nx),bool)
    for i in np.where(g.phot_g_mean_mag<18.5)[0]:
        rad=2.5+0.8*max(0,16-g.phot_g_mean_mag[i]); bm&=np.hypot(xx-px[i],yy-py[i])>rad
    bk=np.median(fl[:,bm],axis=1)
    x0,y0=px[0],py[0]; r=np.hypot(xx-x0,yy-y0)
    sub=fl-bk[:,None,None]
    f1=sub[:,r<1.0].sum(1); f3=sub[:,r<1.6].sum(1); f5=sub[:,r<2.3].sum(1)
    ap=r<2.3; tot=sub[:,ap].sum(1)
    cx=(sub[:,ap]*xx[ap]).sum(1)/tot; cy=(sub[:,ap]*yy[ap]).sum(1)/tot
    print(s,len(t),'cad %.1f min'%(np.median(np.diff(t))*1440),'pos %.2f %.2f'%(x0,y0),'bkgpix',bm.sum(),'med f3 %.1f bkg %.1f'%(np.median(f3),np.median(bk)),'q!=0 frac %.3f'%np.mean(q!=0),flush=True)
    for k,v in zip('t f1 f3 f5 bkg q s cx cy'.split(),[t,f1,f3,f5,bk,q,np.full(len(t),s),cx,cy]): rows[k].append(v)
np.savez('lc_raw.npz',**{k:np.concatenate(v) for k,v in rows.items()})
