import numpy as np, glob, json, pandas as pd
from astropy.io import fits; from astropy.wcs import WCS
from scipy.ndimage import median_filter
P0=11.718181; T0=1329.5262; D=1.40/24   # prior ephemeris (BTJD), T14 in days
RA16,DE16,PMRA,PMDE=66.18983,-62.00844,159.64,15.867  # placeholders, overwritten from gaia file
def gaia():
    g=pd.read_csv('gaia_field.csv'); return g
def pos_at(g,year):
    dt=year-2016.0
    de=g.dec.values+np.nan_to_num(g.pmdec.values)*dt/3.6e6
    ra=g.ra.values+np.nan_to_num(g.pmra.values)*dt/3.6e6/np.cos(np.radians(g.dec.values))
    return ra,de
def load(s):
    h=fits.open(f'cut/s{s}.fits'); d=h[1].data; w=WCS(h[2].header)
    t=d['TIME']; fl=d['FLUX'].astype(float); q=d['QUALITY']
    ok=np.isfinite(t)&np.all(np.isfinite(fl),axis=(1,2))
    return t[ok],fl[ok],q[ok],w,h[1].header
def phase(t,P=P0,t0=T0): return (((t-t0)/P+0.5)%1-0.5)*P
def detr(t,f,intr,win=0.5,gap=0.3):
    out=np.full_like(f,np.nan)
    for seg in np.split(np.arange(len(t)),np.where(np.diff(t)>gap)[0]+1):
        if len(seg)<20: continue
        cad=np.median(np.diff(t[seg])); n=int(win/cad)|1
        y=f[seg].copy(); m=intr[seg]
        if m.all(): continue
        y[m]=np.interp(t[seg][m],t[seg][~m],y[~m]); out[seg]=f[seg]/median_filter(y,size=n,mode='nearest')
    return out
