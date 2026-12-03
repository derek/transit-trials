import pandas as pd, numpy as np, warnings; warnings.filterwarnings('ignore')
from astroquery.mast import Catalogs
import astropy.units as u
from astropy.coordinates import SkyCoord
from concurrent.futures import ThreadPoolExecutor
r=pd.read_csv('rvoi.csv'); o=pd.read_csv('dr4_orbits_rvoi.csv')
o=o[o.solution_type.isin(['SB1','AstroSpectroSB1'])]
m=r.merge(o,on='source_id',how='left',suffixes=('_list',''))
# Kepler-1541 has one SB1 row; keep one SB1-type row per star
m=m.sort_values('solution_type').drop_duplicates('source_id')
m['in_scope']=m.period<=40
m.to_csv('rvoi_sb1.csv',index=False)
s=m[m.in_scope].reset_index(drop=True)
print(len(m),'stars;',len(s),'with SB1 period <= 40 d;',m.period.isna().sum(),'no DR4 SB1 orbit')
def job(r):
    dt=-17.5
    dec=r.dec+r.pmdec*dt/3.6e6; ra=r.ra+r.pmra*dt/3.6e6/np.cos(np.radians(r.dec))
    err=''
    for k in range(3):
        try:
            t=Catalogs.query_region(SkyCoord(ra,dec,unit='deg'),radius=10*u.arcsec,catalog='TIC').to_pandas(); break
        except Exception as e: t=None; err=str(e)
    if t is None: return dict(source_id=r.source_id,tic=None,tic_status='UNMEASURED '+err[:100])
    t=t[t.objType=='STAR'] if 'objType' in t else t
    if not len(t): return dict(source_id=r.source_id,tic=None,tic_status='no TIC within 10"')
    sep=3600*np.hypot((t.ra-ra)*np.cos(np.radians(dec)),t.dec-dec)
    t=t.assign(sep=sep).sort_values('sep'); b=t.iloc[0]
    return dict(source_id=r.source_id,tic=int(b.ID),tic_sep=b.sep,Tmag=b.Tmag,Teff=b.Teff,rad=b.rad,mass=b.mass,logg=b.logg,n_tic_10=len(t),contratio=b.contratio,tic_status='measured' if b.sep<1.5 else 'far')
with ThreadPoolExecutor(8) as ex: rows=list(ex.map(job,[x for x in s.itertuples()]))
s=s.merge(pd.DataFrame(rows),on='source_id'); s.to_csv('sample.csv',index=False)
print(s.tic_status.value_counts()); print(s[['gaia_candidate_id','known_system','tic','tic_sep','Tmag','Teff','rad','mass','period','semi_amplitude_primary']].to_string())
