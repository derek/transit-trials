import numpy as np, glob, sys, json
from astropy.io import fits; from astropy.wcs import WCS
from astropy.coordinates import SkyCoord; import astropy.units as u
from scipy.ndimage import median_filter
def phot(tic,ra,de):
    T=[];F=[];S=[]
    for fn in glob.glob(f'cut/{tic}_s*.fits'):
        s=int(fn.split('_s')[-1][:-5])
        h=fits.open(fn); d=h[1].data; w=WCS(h[2].header)
        t=d['TIME']; fl=d['FLUX']; q=(d['QUALITY']==0)&np.isfinite(t)&np.all(np.isfinite(fl),axis=(1,2)); t=t[q]; fl=fl[q]
        if len(t)<100: continue
        px,py=w.world_to_pixel(SkyCoord(ra*u.deg,de*u.deg)); yy,xx=np.mgrid[:fl.shape[1],:fl.shape[2]]
        r=np.hypot(xx-float(px),yy-float(py)); ap=r<1.2; bk=r>4
        f=fl[:,ap].sum(1)-np.median(fl[:,bk],1)*ap.sum()
        f=f/np.median(f); T.append(t);F.append(f);S.append(np.full(len(t),s))
    t,f,s=map(np.concatenate,(T,F,S)); o=np.argsort(t); return t[o],f[o],s[o]
def detr(t,f,P,t0,D):
    out=np.empty_like(f); intr=np.abs(((t-t0)/P+0.5)%1-0.5)*P<D
    for seg in np.split(np.arange(len(t)),np.where(np.diff(t)>0.5)[0]+1):
        cad=np.median(np.diff(t[seg])) if len(seg)>2 else 0.02; n=int(0.5/cad)|1
        y=f[seg].copy(); m=intr[seg]
        if m.all() or len(seg)<5: out[seg]=np.nan; continue
        y[m]=np.interp(t[seg][m],t[seg][~m],y[~m]); out[seg]=f[seg]/median_filter(y,size=n,mode='nearest')
    return out
if __name__=='__main__':
    tic,ra,de,P,t0,D=int(sys.argv[1]),*map(float,sys.argv[2:7]); spoc=set(map(int,sys.argv[7].split(',')))
    t,f,s=phot(tic,ra,de); fd=detr(t,f,P,t0,D); g=np.isfinite(fd); t,fd,s=t[g],fd[g],s[g]
    x=(((t-t0)/P+0.5)%1-0.5)*P; ine=np.abs(x)<0.35*D; oot=(np.abs(x)>D)&(np.abs(x)<4*D)
    for lab,m in [('SPOC sectors',np.isin(s,list(spoc))),('new sectors (not in search)',~np.isin(s,list(spoc)))]:
        a=ine&m; b=oot&m; sd=np.std(fd[b])
        print(lab,'sectors',sorted(set(s[m])), 'n_in',a.sum(),'depth %.5f +- %.5f'%(np.mean(fd[b])-np.mean(fd[a]), sd/np.sqrt(max(a.sum(),1))))
    # per sector
    for sec in sorted(set(s)):
        a=ine&(s==sec); b=oot&(s==sec)
        if a.sum()>0: print(sec, 'n_in',a.sum(),'depth %.4f +- %.4f'%(np.mean(fd[b])-np.mean(fd[a]), np.std(fd[b])/np.sqrt(a.sum())))
    np.savez(f'tesscut_{tic}.npz',t=t,f=fd,s=s)
