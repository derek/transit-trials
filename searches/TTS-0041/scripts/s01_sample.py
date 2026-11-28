"""Step 1: map the 214 Gaia DR3 transit candidates (vari_planetary_transit) to TIC stars.
Gaia DR3 id -> DR2 id (gaiadr3.dr2_neighbourhood) -> TIC row whose GAIA (DR2) column matches,
found with a 15-arcsec MAST TIC cone around the Gaia position. Fallback: nearest TIC star with
|Tmag - (G-0.4)| < 1.5 within 5 arcsec, flagged match='position'."""
import sys, json, io
sys.path.insert(0, '/mnt/project-files/shared-data')
import numpy as np, pandas as pd, lccache as lc
from concurrent.futures import ThreadPoolExecutor

g = pd.read_csv('data/dr3_vari_planetary_transit.csv')
ids = ','.join(str(s) for s in g.source_id)
nb = lc._tap_csv(lc.GAIA_TAP, "SELECT dr3_source_id, dr2_source_id, angular_distance, magnitude_difference "
                 "FROM gaiadr3.dr2_neighbourhood WHERE dr3_source_id IN (%s)" % ids)
nb = nb.sort_values('angular_distance').drop_duplicates('dr3_source_id')
g = g.merge(nb, left_on='source_id', right_on='dr3_source_id', how='left')

def cone(ra, dec, r=15/3600):
    req = {"service": "Mast.Catalogs.Tic.Cone", "format": "json",
           "params": {"ra": ra, "dec": dec, "radius": r}}
    b = lc._http("https://mast.stsci.edu/api/v0/invoke", method="POST",
                 data={"request": json.dumps(req)}, allow_404=False)
    out = json.loads(b)
    return pd.DataFrame(out["data"])

def one(row):
    try:
        c = cone(row.ra, row.dec)
    except Exception as e:
        return dict(source_id=row.source_id, tic=None, match='unmeasured', note=str(e)[:100])
    if not len(c):
        return dict(source_id=row.source_id, tic=None, match='none')
    c['GAIA'] = c['GAIA'].astype(str)
    hit = c[c.GAIA == str(int(row.dr2_source_id))] if pd.notna(row.dr2_source_id) else c.iloc[:0]
    if len(hit):
        r = hit.iloc[0]; m = 'dr2_id'
    else:
        c = c[(c.dstArcSec < 5) & ((c.Tmag - (row.phot_g_mean_mag - 0.4)).abs() < 1.5)].sort_values('dstArcSec')
        if not len(c):
            return dict(source_id=row.source_id, tic=None, match='none')
        r = c.iloc[0]; m = 'position'
    return dict(source_id=row.source_id, tic=int(r.ID), match=m, sep_arcsec=float(r.dstArcSec),
                Tmag=r.Tmag, Teff=r.Teff, rad=r.rad, mass=r.mass, d=r.d, n_tic_15as=len(c))

with ThreadPoolExecutor(8) as ex:
    res = list(ex.map(one, [r for r in g.itertuples()]))
m = g.merge(pd.DataFrame(res), on='source_id')
m.to_csv('data/sample.csv', index=False)
print(m.match.value_counts())
print(m[['source_id','tic','Tmag','transit_period','transit_depth','transit_duration']].head())
