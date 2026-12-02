import pandas as pd, numpy as np, warnings; warnings.filterwarnings('ignore')
from astroquery.mast import Catalogs
import astropy.units as u
from astropy.coordinates import SkyCoord
from concurrent.futures import ThreadPoolExecutor
c=pd.read_parquet('cands_all.parquet').head(160).reset_index(drop=True)
def job(r):
    dt=-17.5  # DR4 epoch J2017.5 -> TIC J2000
    dec=r.dec+r.pmdec*dt/3.6e6; ra=r.ra+r.pmra*dt/3.6e6/np.cos(np.radians(r.dec))
    for k in range(3):
        try:
            t=Catalogs.query_region(SkyCoord(ra,dec,unit='deg'),radius=10*u.arcsec,catalog='TIC').to_pandas(); break
        except Exception as e: t=None; err=str(e)
    if t is None: return dict(source_id=r.source_id,tic=None,tic_status='UNMEASURED '+err[:100])
    t=t[t.objType=='STAR'] if 'objType' in t else t
    if not len(t): return dict(source_id=r.source_id,tic=None,tic_status='no TIC within 10"')
    sep=3600*np.hypot((t.ra-ra)*np.cos(np.radians(dec)),t.dec-dec)
    t=t.assign(sep=sep, dG=abs(t.GAIAmag.astype(float)-r.phot_g_mean_mag)).sort_values('sep')
    b=t.iloc[0]
    return dict(source_id=r.source_id,tic=int(b.ID),tic_sep=b.sep,tic_dG=b.dG,Tmag=b.Tmag,Teff=b.Teff,rad=b.rad,mass=b.mass,n_tic_10=len(t),dr2=b.GAIA,tic_status='measured')
with ThreadPoolExecutor(8) as ex: rows=list(ex.map(job,[r for r in c.itertuples()]))
m=c.merge(pd.DataFrame(rows),on='source_id'); m.to_csv('sample.csv',index=False)
print(m.tic_status.value_counts()); print(m[['tic','tic_sep','tic_dG','Tmag','period','inclination','phot_g_mean_mag']].describe().to_string())
