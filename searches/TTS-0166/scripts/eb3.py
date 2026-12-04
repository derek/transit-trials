import pandas as pd, numpy as np, warnings; warnings.filterwarnings('ignore')
from astroquery.mast import Catalogs
import astropy.units as u
from astropy.coordinates import SkyCoord
e=pd.read_csv('eb3_pos.csv'); out=[]
for r in e.itertuples():
    dec=r.dec+r.pmdec*-17.5/3.6e6; ra=r.ra+r.pmra*-17.5/3.6e6/np.cos(np.radians(r.dec))
    t=Catalogs.query_region(SkyCoord(ra,dec,unit='deg'),radius=6*u.arcsec,catalog='TIC').to_pandas()
    t['sep']=3600*np.hypot((t.ra-ra)*np.cos(np.radians(dec)),t.dec-dec)
    t=t.sort_values('sep'); print(r.source_id); print(t[['ID','Tmag','Teff','rad','mass','sep','GAIA']].head(3).to_string())
