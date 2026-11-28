# KNOWN BUG (kept for the record, do not reuse): inside the sector loop the PSF width `s` overwrites the
# sector number, and the per-transit-scatter noise estimate is unstable. Replaced by diffcen.py + hostfit.py.
import numpy as np, requests, zipfile, io, os, sys, json, pandas as pd, glob
from astropy.io import fits; from astropy.wcs import WCS
from astropy.coordinates import SkyCoord; import astropy.units as u
from scipy.optimize import least_squares
G="https://gaia.ari.uni-heidelberg.de/tap/sync"
def gaia(ra,de,r=150,gmax=21):
    q=f"SELECT source_id,ra,dec,pmra,pmdec,phot_g_mean_mag as g,bp_rp FROM gaiadr3.gaia_source WHERE 1=CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',{ra},{de},{r/3600})) AND phot_g_mean_mag<{gmax}"
    return pd.read_csv(io.StringIO(requests.post(G,data=dict(REQUEST='doQuery',LANG='ADQL',FORMAT='csv',QUERY=q),timeout=120).text))
def sectors(ra,de):
    r=requests.get(f"https://mast.stsci.edu/tesscut/api/v0.1/sector?ra={ra}&dec={de}&radius=0m",timeout=120).json()
    return [int(x['sector']) for x in r['results']]
def cut(tic,ra,de,s,n=11):
    fn=f'cut/{tic}_s{s}.fits'
    if not os.path.exists(fn):
        for k in range(3):
            try:
                z=requests.get(f"https://mast.stsci.edu/tesscut/api/v0.1/astrocut?ra={ra}&dec={de}&y={n}&x={n}&sector={s}",timeout=600)
                zf=zipfile.ZipFile(io.BytesIO(z.content)); open(fn,'wb').write(zf.read(zf.namelist()[0])); break
            except Exception as e: err=e
    return fn if os.path.exists(fn) else None
def psf(xx,yy,x0,y0,s): return np.exp(-((xx-x0)**2+(yy-y0)**2)/(2*s*s))
def analyse(tic,ra,de,P,t0,D,nmax=None):
    g=gaia(ra,de); g['T']=g.g-np.where(g.bp_rp>2,1.4,0.5)  # rough
    tg=SkyCoord(ra*u.deg,de*u.deg); g['sep']=SkyCoord(g.ra.values*u.deg,g.dec.values*u.deg).separation(tg).arcsec
    it=int(np.argmin(g.sep)); 
    out=[]; secs=sectors(ra,de)[:nmax]
    for s in secs:
        fn=cut(tic,ra,de,s)
        if fn is None: continue
        h=fits.open(fn); d=h[1].data; w=WCS(h[2].header)
        t=d['TIME']; fl=d['FLUX']; q=(d['QUALITY']==0)&np.isfinite(t)&np.all(np.isfinite(fl),axis=(1,2)); t=t[q]; fl=fl[q]
        ph=((t-t0)/P+0.5)%1-0.5; x=ph*P
        ine=np.abs(x)<0.4*D; oot=(np.abs(x)>0.8*D)&(np.abs(x)<2.5*D)
        if ine.sum()<3: continue
        # local per-transit difference to cancel slow drifts
        ep=np.round((t-t0)/P); Ds=[];W=[]
        for e in np.unique(ep[ine]):
            a=ine&(ep==e); b=oot&(ep==e)
            if b.sum()>=3: Ds.append(np.mean(fl[b],0)-np.mean(fl[a],0)); W.append(a.sum())
        if not Ds: continue
        Dimg=np.average(Ds,axis=0,weights=W); O=np.median(fl[oot],0)
        Ds=np.array(Ds); 
        # pixel noise from scatter of per-transit differences
        nE=len(Ds); Eimg=np.std(Ds,0)/np.sqrt(max(nE-1,1)) if nE>3 else np.full(Dimg.shape,np.std(Dimg))
        yy,xx=np.mgrid[:O.shape[0],:O.shape[1]]
        px,py=w.world_to_pixel(SkyCoord(g.ra.values*u.deg,g.dec.values*u.deg))
        inb=(px>-2)&(px<O.shape[1]+1)&(py>-2)&(py<O.shape[0]+1)
        # fit O: background + amplitudes at Gaia positions, common sigma and offset
        idx=np.where(inb&(g['T']<g['T'][it]+4))[0]
        def model(p,img_amps=None):
            s,dx,dy,bk=p[:4]; A=p[4:]
            m=np.full(O.shape,bk)
            for a,i in zip(A,idx): m+=a*psf(xx,yy,px[i]+dx,py[i]+dy,s)
            return m
        p0=[0.8,0,0,np.percentile(O,10)]+[max(O.max()*10**(-0.4*(g['T'][i]-g['T'].min())),1) for i in idx]
        r=least_squares(lambda p:(model(p)-O).ravel(),p0,bounds=([0.4,-1,-1,-np.inf]+[0]*len(idx),[2,1,1,np.inf]+[np.inf]*len(idx)))
        s,dx,dy=r.x[:3]
        # fit difference image with amplitudes per source (same psf), plus constant
        M=np.array([psf(xx,yy,px[i]+dx,py[i]+dy,s).ravel() for i in idx]+[np.ones(O.size)]).T
        wgt=1/np.maximum(Eimg.ravel(),1e-6)
        amp,_,_,_=np.linalg.lstsq(M*wgt[:,None],Dimg.ravel()*wgt,rcond=None)
        cov=np.linalg.pinv((M*wgt[:,None]).T@(M*wgt[:,None]))
        # also free-position single-source fit
        def m1(p): return (p[0]*psf(xx,yy,p[1],p[2],s)+p[3]-Dimg).ravel()*wgt
        r1=least_squares(m1,[max(Dimg.max(),1e-3),px[it]+dx,py[it]+dy,0])
        sky=w.pixel_to_world(r1.x[1]-dx,r1.x[2]-dy)
        oA=dict(zip(idx,r.x[4:]))
        res=dict(sector=s,ntr=nE,diff_centroid_offset_arcsec=float(sky.separation(tg).arcsec))
        for j,i in enumerate(idx):
            res[f'src{i}']=(float(amp[j]),float(np.sqrt(cov[j,j])),float(amp[j]/oA[i]) if oA[i]>0 else np.nan)
        out.append(res)
    return g,it,out
if __name__=='__main__':
    tic,ra,de,P,t0,D=int(sys.argv[1]),*map(float,sys.argv[2:7])
    g,it,out=analyse(tic,ra,de,P,t0,D)
    json.dump(dict(gaia=g.to_dict('records'),it=it,out=out),open(f'pix_{tic}.json','w'))
    # combine
    keys=[k for k in out[0] if k.startswith('src')] if out else []
    print('target index',it, 'sectors',len(out))
    for k in sorted(set(k for o in out for k in o if k.startswith('src')),key=lambda k:int(k[3:])):
        v=np.array([o[k][:2] for o in out if k in o]); fr=np.array([o[k][2] for o in out if k in o])
        wv=1/v[:,1]**2; a=np.sum(v[:,0]*wv)/wv.sum(); e=1/np.sqrt(wv.sum())
        i=int(k[3:]); print(k,'sep %.1f" T~%.1f'%(g.sep[i],g['T'][i]),'diff amp %.1f +- %.1f (%.1f sigma)'%(a,e,a/e),'median frac depth %.4f'%np.nanmedian(fr))
    print('diff-centroid offsets (arcsec):',[round(o['diff_centroid_offset_arcsec'],1) for o in out])
