import pandas as pd, numpy as np, requests, io
from astropy.io import fits; from astropy.wcs import WCS
from astropy.coordinates import SkyCoord; import astropy.units as u
v=pd.read_csv('vet.csv'); d=pd.read_csv('xm2.csv')
G="https://gea.esac.esa.int/tap-server/tap/sync"
for tic in [64143376,53820968,47592912,52914861,96795845,96387897,96517332,65538814]:
    r=v[v.tic==tic].iloc[0]; x=d[d.tic==tic].iloc[0]
    h=fits.open(f'cut/{tic}_s33.fits'); dat=h[1].data; w=WCS(h[2].header)
    t=dat['TIME']; fl=dat['FLUX']; q=(dat['QUALITY']==0)&np.isfinite(t)&np.all(np.isfinite(fl),axis=(1,2)); t=t[q]; fl=fl[q]
    ph=((t-r.t0)/r.P+0.5)%1-0.5; hw=0.3*r.dur_h/24/r.P
    # include secondary eclipses too to boost SNR
    ph2=((t-r.t0)/r.P)%1-0.5
    ine=(np.abs(ph)<hw)|(np.abs(ph2)<hw) if r.sec>0.5*r.pri else np.abs(ph)<hw
    oot=((np.abs(ph)>2*hw)&(np.abs(ph)<5*hw))|((np.abs(ph2)>2*hw)&(np.abs(ph2)<5*hw))
    D=np.median(fl[oot],0)-np.median(fl[ine],0)
    pk=np.unravel_index(np.argmax(D),D.shape); y0,x0=pk
    sub=D[y0-1:y0+2,x0-1:x0+2]; yy,xx=np.mgrid[y0-1:y0+2,x0-1:x0+2]
    cx=(sub*xx).sum()/sub.sum(); cy=(sub*yy).sum()/sub.sum()
    sky=w.pixel_to_world(cx,cy)
    q=f"SELECT source_id,ra,dec,phot_g_mean_mag FROM gaiadr3.gaia_source WHERE 1=CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',{sky.ra.deg},{sky.dec.deg},{100/3600})) AND phot_g_mean_mag<17"
    g=pd.read_csv(io.StringIO(requests.post(G,data=dict(REQUEST='doQuery',LANG='ADQL',FORMAT='csv',QUERY=q),timeout=120).text))
    g['sep_from_diffcentroid']=SkyCoord(g.ra.values*u.deg,g.dec.values*u.deg).separation(sky).arcsec
    tsep=SkyCoord(x.ra*u.deg,x.dec*u.deg).separation(sky).arcsec
    g=g.sort_values('sep_from_diffcentroid')
    print(f"\nTIC {tic}: diff-image centroid is {tsep:.1f}\" from target"); print(g.head(4).to_string(index=False))
