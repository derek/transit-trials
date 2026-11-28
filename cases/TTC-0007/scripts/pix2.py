import numpy as np, json, sys, glob, pandas as pd
from astropy.io import fits; from astropy.wcs import WCS
from astropy.coordinates import SkyCoord; import astropy.units as u
from scipy.ndimage import median_filter
from scipy.optimize import least_squares
import pix
def psf(xx,yy,x0,y0,s): return np.exp(-((xx-x0)**2+(yy-y0)**2)/(2*s*s))
def sector(fn,P,t0,D,g,tg):
    h=fits.open(fn); d=h[1].data; w=WCS(h[2].header)
    t=d['TIME']; fl=d['FLUX'].astype(float); q=(d['QUALITY']==0)&np.isfinite(t)&np.all(np.isfinite(fl),axis=(1,2)); t=t[q]; fl=fl[q]
    if len(t)<100: return None
    cad=np.median(np.diff(t)); n=int(0.5/cad)|1
    ph=((t-t0)/P+0.5)%1-0.5; x=ph*P; ine=np.abs(x)<0.4*D; tr=np.abs(x)<0.7*D
    if ine.sum()<2: return None
    ny,nx=fl.shape[1:]; F=fl.reshape(len(t),-1)
    med=np.median(F,0)
    # per-pixel trend computed with in-transit points masked (replaced by interpolation)
    R=np.empty_like(F)
    for j in range(F.shape[1]):
        y=F[:,j].copy(); y[tr]=np.interp(t[tr],t[~tr],y[~tr])
        R[:,j]=F[:,j]-median_filter(y,size=n,mode='nearest')
    dep=-R[ine].mean(0)
    # null distribution: same statistic at random phase shifts
    rng=np.random.default_rng(0); nulls=[]
    for k in range(60):
        sh=rng.uniform(0.1,0.9)*P; ph2=((t-t0-sh)/P+0.5)%1-0.5; m=(np.abs(ph2*P)<0.4*D)&~tr
        if m.sum()>=2: nulls.append(-R[m].mean(0)*np.sqrt(m.sum()/ine.sum()))
    err=np.std(nulls,0); good=(med>0)&(err>0)
    err=np.where(good,np.maximum(err,0.2*np.median(err[good])),np.inf)
    yy,xx=np.mgrid[:ny,:nx]; px,py=w.world_to_pixel(SkyCoord(g.ra.values*u.deg,g.dec.values*u.deg))
    inb=(px>-1.5)&(px<nx+0.5)&(py>-1.5)&(py<ny+0.5)
    it=int(np.argmin(g.sep)); idx=np.where(inb&(g['T']<g['T'][it]+5))[0]
    O=med.reshape(ny,nx)
    def model(p):
        s,dx,dy,bk=p[:4]; m=np.full(O.shape,bk)
        for a,i in zip(p[4:],idx): m+=a*psf(xx,yy,px[i]+dx,py[i]+dy,s)
        return m
    p0=[0.9,0,0,np.percentile(O,10)]+[max(O.max()*10**(-0.4*(g['T'][i]-g['T'][it])),1) for i in idx]
    r=least_squares(lambda p:(model(p)-O).ravel(),p0,bounds=([0.4,-1,-1,-np.inf]+[0]*len(idx),[2,1,1,np.inf]+[np.inf]*len(idx)))
    s,dx,dy=r.x[:3]; oA=r.x[4:]
    M=np.array([psf(xx,yy,px[i]+dx,py[i]+dy,s).ravel() for i in idx]+[np.ones(O.size)]).T
    wgt=1/err
    A=M*wgt[:,None]; amp=np.linalg.lstsq(A,dep*wgt,rcond=None)[0]; cov=np.linalg.pinv(A.T@A)
    return dict(idx=idx.tolist(),amp=amp[:-1].tolist(),err=np.sqrt(np.diag(cov))[:-1].tolist(),oA=oA.tolist())
if __name__=='__main__':
    tic,ra,de,P,t0,D=int(sys.argv[1]),*map(float,sys.argv[2:7])
    g=pix.gaia(ra,de); g['T']=g.g-np.where(g.bp_rp>2,1.4,0.5)
    tg=SkyCoord(ra*u.deg,de*u.deg); g['sep']=SkyCoord(g.ra.values*u.deg,g.dec.values*u.deg).separation(tg).arcsec
    acc={}
    fs=glob.glob(f'cut/{tic}_s*.fits')
    if not fs:
        for s in pix.sectors(ra,de): pix.cut(tic,ra,de,s)
        fs=glob.glob(f'cut/{tic}_s*.fits')
    ns=0
    for fn in fs:
        try: r=sector(fn,P,t0,D,g,tg)
        except Exception as e: r=None
        if r is None: continue
        ns+=1
        for i,a,e,o in zip(r['idx'],r['amp'],r['err'],r['oA']):
            acc.setdefault(i,[]).append((a,e,o))
    rows=[]
    for i,v in acc.items():
        v=np.array(v); wv=1/v[:,1]**2; a=np.sum(v[:,0]*wv)/wv.sum(); e=1/np.sqrt(wv.sum()); fr=np.sum(v[:,0]*wv/np.maximum(v[:,2],1e-9))/wv.sum()
        rows.append(dict(sep=round(g.sep[i],1),G=g.g[i],bp_rp=g.bp_rp[i],sigma=a/e,frac_depth=fr,nsec=len(v)))
    out=pd.DataFrame(rows).sort_values('sigma',ascending=False)
    print(f'TIC {tic}: {ns} sectors'); print(out.head(6).round(4).to_string(index=False))
    out.to_csv(f'pix2_{tic}.csv',index=False)
