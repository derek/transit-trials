"""Sample: Gaia DR3 orbit solutions whose unseen companion is < 80 Jupiter masses (wobble.py masses,
discovery-gaia-dr4/data/dr3_wobble_masses.csv, 871 rows) -> TIC ids by a small MAST cone per star
(TIC's GAIA column holds DR2 ids, so we match on position + DR2 id where it equals the DR3 id,
else nearest star with |Tmag - G| < 1.5).   cd data && python3 ../scripts/s01_sample.py"""
import sys, time
import numpy as np, pandas as pd
from concurrent.futures import ThreadPoolExecutor
from astroquery.mast import Catalogs
SRC = '/mnt/project-files/discovery-gaia-dr4/data/dr3_wobble_masses.csv'
d = pd.read_csv(SRC)
d = d[d.M2_mjup < 80].copy()

def one(r):
    for tries in range(3):
        try:
            t = Catalogs.query_region(f'{r.ra} {r.dec}', radius=0.006, catalog='TIC').to_pandas()
            break
        except Exception as e:
            err = str(e); time.sleep(3)
    else:
        return dict(source_id=r.source_id, tic=None, match='unmeasured', note=err[:80])
    if not len(t):
        return dict(source_id=r.source_id, tic=None, match='none')
    t['GAIA'] = pd.to_numeric(t['GAIA'], errors='coerce')
    m = t[t.GAIA == r.source_id]
    if len(m):
        x, how = m.iloc[0], 'gaia_id'
    else:
        t = t[(pd.to_numeric(t.Tmag, errors='coerce') - r.phot_g_mean_mag).abs() < 1.5]
        if not len(t):
            return dict(source_id=r.source_id, tic=None, match='none')
        x, how = t.sort_values('dstArcSec').iloc[0], 'position'
    return dict(source_id=r.source_id, tic=int(x.ID), match=how, Tmag=float(x.Tmag), Teff=x.Teff,
                rad=x.rad, mass=x.mass, dist_arcsec=float(x.dstArcSec), contratio=x.contratio)

with ThreadPoolExecutor(8) as ex:
    rows = list(ex.map(one, [r for r in d.itertuples()]))
m = pd.DataFrame(rows).merge(d, on='source_id')
m.to_csv('sample_all.csv', index=False)
print(m.match.value_counts())
