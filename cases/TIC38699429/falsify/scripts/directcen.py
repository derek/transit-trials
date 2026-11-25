import numpy as np, json, sys, pandas as pd
sys.path.insert(0,'scripts'); from common import *
from astropy.coordinates import SkyCoord; import astropy.units as u
from scipy.optimize import least_squares
g=gaia(); info=json.load(open('psfinfo.json')); d=pd.read_csv('diffimg.csv').set_index('s')
rows=[]
for s in d.index:
    if s in (3,10,65): continue
    t,fl,q,w,hd=load(s); O=np.median(fl[q==0],0); I=info[str(s)]; sg=min(max(I['sig'],0.6),1.0); dx,dy=I['dx'],I['dy']
    ra,de=pos_at(g,I['yr']); px,py=w.world_to_pixel(SkyCoord(ra*u.deg,de*u.deg)); px=px+dx;py=py+dy
    ny,nx=O.shape; yy,xx=np.mgrid[:ny,:nx]
    idx=[i for i in np.where(g.phot_g_mean_mag<18)[0] if -1.5<px[i]<nx+.5 and -1.5<py[i]<ny+.5]
    M=np.array([np.exp(-((xx-px[i])**2+(yy-py[i])**2)/(2*sg*sg)).ravel() for i in idx]+[np.ones(nx*ny),(xx-7).ravel(),(yy-7).ravel()]).T
    c=np.linalg.lstsq(M,O.ravel(),rcond=None)[0]; c2=c.copy(); c2[idx.index(0)]=0
    T=O-(M@c2).reshape(ny,nx)   # target-only image
    box=(np.abs(xx-px[0])<3.5)&(np.abs(yy-py[0])<3.5)
    r=least_squares(lambda p:(p[0]*np.exp(-((xx-p[1])**2+(yy-p[2])**2)/(2*sg*sg))+p[3]-T)[box],[T.max(),px[0],py[0],0])
    sky=w.pixel_to_world(r.x[1]-dx,r.x[2]-dy)
    rows.append((s,(sky.ra.deg-ra[0])*np.cos(np.radians(de[0]))*3600,(sky.dec.deg-de[0])*3600,d.dra[s],d.dde[s]))
R=np.array(rows); np.save('directcen.npy',R)
n=len(R); print('direct-image centroid offset: dRA %.2f +- %.2f  dDec %.2f +- %.2f'%(R[:,1].mean(),R[:,1].std()/n**.5,R[:,2].mean(),R[:,2].std()/n**.5))
a=R[:,3]-R[:,1]; b=R[:,4]-R[:,2]
print('dip minus direct: dRA %.2f +- %.2f  dDec %.2f +- %.2f  (median %.2f, %.2f)'%(a.mean(),a.std()/n**.5,b.mean(),b.std()/n**.5,np.median(a),np.median(b)))
