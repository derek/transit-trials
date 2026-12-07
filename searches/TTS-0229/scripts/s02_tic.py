"""Match each Gaia DR4 star to the TESS Input Catalog by position (MAST cone, 10"), moving the DR4 position (epoch 2017.5)
back to 2000 with Gaia's proper motion. Same method as TTS-0169 scripts/tic.py.   python s02_tic.py   (run in the work folder)"""
import pandas as pd, numpy as np, warnings; warnings.filterwarnings('ignore')
from astroquery.mast import Catalogs
import astropy.units as u
from astropy.coordinates import SkyCoord
from concurrent.futures import ThreadPoolExecutor
D = pd.read_parquet('cand_pgeo.parquet'); c = D[D.pgeo >= 0.01].reset_index(drop=True)
def job(r):
    dt = -17.5
    dec = r.dec + r.pmdec * dt / 3.6e6; ra = r.ra + r.pmra * dt / 3.6e6 / np.cos(np.radians(r.dec))
    t = None
    for k in range(3):
        try:
            t = Catalogs.query_region(SkyCoord(ra, dec, unit='deg'), radius=10 * u.arcsec, catalog='TIC').to_pandas(); break
        except Exception as e:
            err = str(e)
    if t is None: return dict(source_id=r.source_id, tic=None, tic_status='UNMEASURED ' + err[:100])
    t = t[t.objType == 'STAR'] if 'objType' in t else t
    if not len(t): return dict(source_id=r.source_id, tic=None, tic_status='no TIC within 10"')
    sep = 3600 * np.hypot((t.ra - ra) * np.cos(np.radians(dec)), t.dec - dec)
    t = t.assign(sep=sep, dG=abs(t.GAIAmag.astype(float) - r.G)).sort_values('sep'); b = t.iloc[0]
    return dict(source_id=r.source_id, tic=int(b.ID), tic_sep=b.sep, tic_dG=b.dG, Tmag=b.Tmag, Teff=b.Teff, rad=b.rad, mass=b.mass,
                n_tic_10=len(t), tic_status='measured')
with ThreadPoolExecutor(8) as ex: rows = list(ex.map(job, [r for r in c.itertuples()]))
m = c.merge(pd.DataFrame(rows), on='source_id'); m.to_parquet('sample_tic.parquet')
print(m.tic_status.str[:12].value_counts()); print(m[['tic_sep', 'tic_dG', 'Tmag', 'rad']].describe().to_string())
