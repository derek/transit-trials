import numpy as np, json, sys
sys.path.insert(0,'scripts'); from common import *
from astropy.coordinates import SkyCoord; import astropy.units as u
from scipy.optimize import least_squares
g=gaia(); secs=[s[0] for s in json.load(open('sectors.json')) if s[0] not in (13,30)]
out={k:[] for k in 't a bk q s'.split()}; nb={}; info={}
sel=np.where((g.phot_g_mean_mag<18.0))[0]  # modelled stars (target idx 0 is included)
for s in secs:
    t,fl,q,w,hd=load(s)
    yr=2000+(np.median(t)+2457000-2451545)/365.25
    ra,de=pos_at(g,yr); px,py=w.world_to_pixel(SkyCoord(ra*u.deg,de*u.deg))
    ny,nx=fl.shape[1:]; yy,xx=np.mgrid[:ny,:nx]
    idx=[i for i in sel if -1.5<px[i]<nx+0.5 and -1.5<py[i]<ny+0.5]
    O=np.median(fl[q==0],0)
    def basis(sg,dx,dy):
        return np.array([np.exp(-((xx-px[i]-dx)**2+(yy-py[i]-dy)**2)/(2*sg*sg)).ravel() for i in idx]+[np.ones(nx*ny),(xx-7).ravel(),(yy-7).ravel()]).T
    def res(p):
        M=basis(*p); c=np.linalg.lstsq(M,O.ravel(),rcond=None)[0]; return M@c-O.ravel()
    r=least_squares(res,[0.8,0,0],bounds=([0.45,-1,-1],[1.6,1,1]))
    M=basis(*r.x); c0=np.linalg.lstsq(M,O.ravel(),rcond=None)[0]
    A=fl.reshape(len(t),-1)@np.linalg.pinv(M).T
    it=idx.index(0)
    tf=c0[it]*2*np.pi*r.x[0]**2  # total flux e/s of target
    print(s,'sigma %.2f dx %.2f dy %.2f'%tuple(r.x),'target flux %.1f e/s'%tf,'resid rms %.1f'%np.std(M@c0-O.ravel()),'nstars',len(idx),flush=True)
    info[s]=dict(sig=r.x[0],dx=r.x[1],dy=r.x[2],tf=tf,px=float(px[0]),py=float(py[0]),yr=yr)
    out['t'].append(t);out['a'].append(A[:,it]*2*np.pi*r.x[0]**2);out['bk'].append(A[:,len(idx)]);out['q'].append(q);out['s'].append(np.full(len(t),s))
    for j,i in enumerate(idx):
        if i!=0 and g.sep[i]<115: nb.setdefault(int(i),[]).append((t,A[:,j]*2*np.pi*r.x[0]**2,q,np.full(len(t),s)))
np.savez('lc_psf.npz',**{k:np.concatenate(v) for k,v in out.items()})
np.savez('lc_nb.npz',**{f'n{i}':np.concatenate([np.vstack([np.asarray(y,float) for y in x]) for x in v],axis=1) for i,v in nb.items()})
json.dump({str(k):v for k,v in info.items()},open('psfinfo.json','w'))
