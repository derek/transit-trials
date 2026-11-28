import pandas as pd, numpy as np, requests, zipfile, io, os, json
from astropy.io import fits; from astropy.wcs import WCS
from astropy.coordinates import SkyCoord; import astropy.units as u
from astropy.timeseries import BoxLeastSquares
from scipy.ndimage import median_filter
S=[('64143376-nb',5610556224480072448,106.425322,-27.285894,6.6199),
   ('47592912-nb',5609107102512577664,104.116463,-28.288725,3.1597),
   ('52914861-nb',5608397333396088320,101.990560,-30.394497,2.0281),
   ('96387897-nb',5608293463908126080,103.857625,-30.085022,3.2051),
   ('65538814',5606306062283395072,108.318048,-29.532090,3.7617),
   ('53820968',5608963852462065664,103.678071,-28.948485,4.9922),
   ('96795845',5607178176858978304,105.054416,-31.383520,5.7338),
   ('96517332',5603980560826968576,104.304298,-32.715258,5.6200),
   ('96517332-nb',5603980560826971008,104.308681,-32.715056,5.6200)]
out={}
for name,gid,ra,dec,P0 in S:
    T=[];F=[]
    for sec in (33,34):
        fn=f'cut/g{gid}_s{sec}.fits'
        if not os.path.exists(fn):
            z=requests.get(f"https://mast.stsci.edu/tesscut/api/v0.1/astrocut?ra={ra}&dec={dec}&y=11&x=11&sector={sec}",timeout=300)
            try: zf=zipfile.ZipFile(io.BytesIO(z.content)); open(fn,'wb').write(zf.read(zf.namelist()[0]))
            except Exception as e: print(name,sec,'nocut'); continue
        h=fits.open(fn); dat=h[1].data; w=WCS(h[2].header)
        t=dat['TIME']; fl=dat['FLUX']; q=(dat['QUALITY']==0)&np.isfinite(t)&np.all(np.isfinite(fl),axis=(1,2)); t=t[q]; fl=fl[q]
        px,py=w.world_to_pixel(SkyCoord(ra*u.deg,dec*u.deg)); ix,iy=int(round(float(px))),int(round(float(py)))
        bkg=np.median(fl.reshape(len(fl),-1),axis=1)
        ap=fl[:,iy-1:iy+1+0,ix-1:ix+1+0] if False else fl[:,iy:iy+1,ix:ix+1]  # single brightest pixel at source
        f=(ap.sum(axis=(1,2))-bkg*ap.shape[1]*ap.shape[2]); f=f/np.median(f)
        T.append(t);F.append(f)
    t=np.concatenate(T); f=np.concatenate(F); o=np.argsort(t); t,f=t[o],f[o]
    fd=f/median_filter(f,size=145,mode='nearest')
    bls=BoxLeastSquares(t,fd)
    per=np.exp(np.linspace(np.log(0.5),np.log(15),30000))
    r=bls.power(per,[0.04,0.06,0.08,0.1,0.13,0.16]); j=np.argmax(r.power)
    Pb=r.period[j]
    # check P, 2P for odd/even
    res={}
    for Pc in (Pb,2*Pb):
        rr=bls.power(np.linspace(Pc*0.998,Pc*1.002,3000),[0.04,0.06,0.08,0.1,0.13,0.16]); k=np.argmax(rr.power)
        st=bls.compute_stats(rr.period[k],rr.duration[k],rr.transit_time[k])
        res[round(Pc,5)]=dict(P=rr.period[k],t0=rr.transit_time[k],dur_h=rr.duration[k]*24,depth=rr.depth[k],dep_err=rr.depth_err[k],
          odd=st['depth_odd'][0],odd_e=st['depth_odd'][1],even=st['depth_even'][0],even_e=st['depth_even'][1],half=st['depth_half'][0],half_e=st['depth_half'][1])
    noise=1.4826*np.median(np.abs(fd-1))
    print(f"\n{name} G{gid} bls P={Pb:.5f}, noise={noise:.4f}, n={len(t)}")
    for k,vv in res.items(): print('  ',{a:(round(b,5) if isinstance(b,float) else b) for a,b in vv.items()})
    np.save(f'cut/lc_{gid}.npy',np.vstack([t,f]))
