"""Sample: hot (A/F) stars near the south ecliptic pole that have TESS-SPOC light curves.
1. Gaia DR3 (Heidelberg TAP mirror, 1-degree Dec strips): G < 11, BP-RP < 0.45 (about Teff > 6,700 K),
   within 6 deg of (RA 90, Dec -66.5607). 312 sources.
2. TIC ids: matched within 3" to the TESS-SPOC sector 13 target list
   (https://archive.stsci.edu/hlsps/tess-spoc/target_lists/s0013.csv), because the MAST TIC catalogue
   service timed out for cone searches on 2026-11-27. 212 matched, 210 unique TIC ids -> sample.csv.
   The 100 unmatched are mostly stars SPOC did not process in sector 13 (no TESS-SPOC light curve then).
"""
import requests, io, pandas as pd, numpy as np, concurrent.futures as cf
from astropy.coordinates import SkyCoord; import astropy.units as u
def q(d0):
    s = f"""SELECT source_id, ra, dec, phot_g_mean_mag, bp_rp, parallax, ruwe FROM gaiadr3.gaia_source
WHERE dec BETWEEN {d0} AND {d0+1} AND 1=CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',90.0,-66.5607,6.0)) AND phot_g_mean_mag<11.0 AND bp_rp<0.45"""
    r = requests.post('https://gaia.ari.uni-heidelberg.de/tap/sync', data={'REQUEST': 'doQuery', 'LANG': 'ADQL', 'FORMAT': 'csv', 'QUERY': s}, timeout=200)
    return pd.read_csv(io.StringIO(r.text))
with cf.ThreadPoolExecutor(13) as ex:
    g = pd.concat(list(ex.map(q, range(-73, -60)))).drop_duplicates('source_id')
t = pd.read_csv(io.StringIO(requests.get('https://archive.stsci.edu/hlsps/tess-spoc/target_lists/s0013.csv', timeout=300).text))
t.columns = ['TIC', 'RA', 'DEC']
cg = SkyCoord(g.ra.values * u.deg, g.dec.values * u.deg); ct = SkyCoord(t.RA.values * u.deg, t.DEC.values * u.deg)
i, d, _ = cg.match_to_catalog_sky(ct)
g['TIC'] = t.TIC.values[i]; g['sep_arcsec'] = d.arcsec
g[g.sep_arcsec < 3].sort_values('phot_g_mean_mag').drop_duplicates('TIC').to_csv('sample.csv', index=False)
