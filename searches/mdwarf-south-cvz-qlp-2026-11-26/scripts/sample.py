"""Red (M) dwarfs within 10 deg of the south ecliptic pole (RA 90, Dec -66.56), Tmag < 13, from the TIC
(same cuts as searches/mdwarf-north-cvz-2026-11-26/scripts/sample.py). Then:
  - drop stars the verdicts table already shows as searched (any search.screened row with pass/fail/info),
  - keep only stars with NO TESS-SPOC light curve and WITH a QLP light curve (both via lccache).
  run in data/:  python3 ../scripts/sample.py  -> tic_raw.csv, coverage.csv, sample.csv"""
import sys, pandas as pd
from astroquery.mast import Catalogs
sys.path.insert(0, '/mnt/project-files/shared-data'); import lccache as lc, verdicts as vd
import os
if os.path.exists('tic_raw.csv'):
    r = pd.read_csv('tic_raw.csv')
else:
    r = Catalogs.query_criteria(catalog='Tic', coordinates='90.0 -66.5607', radius=10,
                                Teff=[2600, 3900], Tmag=[0, 13], objType='STAR').to_pandas()
    cols = ['ID','Tmag','Teff','rad','mass','logg','d','lumclass','contratio','disposition','GAIA','ra','dec','Vmag','Kmag','rho','plx']
    r = r[cols]; r = r[r.lumclass == 'DWARF']; r = r[r.rad < 0.7]
    r.to_csv('tic_raw.csv', index=False)
print('TIC dwarfs', len(r))
tics = r.ID.astype(int).tolist()
done = vd.checked(tics, test='search.screened')
print('already screened (any outcome)', len(done))
r = r[~r.ID.astype(int).map(lambda t: f'TIC {t}' in done)]
from concurrent.futures import ThreadPoolExecutor
S = lc._session()
def has(t, src, secs):
    """sectors with a light-curve file for this star (HTTP HEAD per observed sector; -1 = outage)"""
    n = 0
    for s in secs:
        try:
            code = S.head(lc.lc_url(t, src, s), timeout=60, allow_redirects=True).status_code
        except Exception:
            return -1
        if code == 200: n += 1
        elif code != 404: return -1
    return n
def cov(t):
    try:
        secs = lc.sectors_observed(t)
    except Exception:
        return dict(ID=t, sectors_observed=-1, spoc_sectors=-1, qlp_sectors=-1)
    return dict(ID=t, sectors_observed=len(secs), spoc_sectors=has(t, 'tess-spoc', secs), qlp_sectors=has(t, 'qlp', secs))
lc.prefetch_lookups(r.ID.astype(int).tolist())
with ThreadPoolExecutor(24) as ex:
    rows = list(ex.map(cov, r.ID.astype(int).tolist()))
c = pd.DataFrame(rows); c.to_csv('coverage.csv', index=False)
s = r.merge(c, on='ID'); s = s[(s.spoc_sectors == 0) & (s.qlp_sectors > 0)]
s.sort_values('Tmag').to_csv('sample.csv', index=False); print('sample', len(s))
