"""Build tic_raw.csv without the big MAST TIC cone query (it timed out through the proxy on 2026-11-26):
1. Gaia DR3 (Heidelberg TAP) within 10 deg of the south ecliptic pole, red and faint enough to include every
   TIC M dwarf with T < 13: bp_rp > 1.6, G < 15.5, parallax > 1 mas (generous; the TIC cuts below decide).
2. TIC rows for those Gaia ids (MAST Filtered.Tic on the GAIA column, chunks of 400; TIC lists DR2 ids,
   which equal DR3 ids for almost all stars; a star whose ids differ is lost, noted in the README).
3. The same TIC cuts as the north-pole run: Teff 2600-3900, Tmag < 13, lumclass DWARF, rad < 0.7.
   run in data/:  python3 ../scripts/tic_select.py -> gaia_pre.csv, tic_raw.csv"""
import io, json, sys, requests, pandas as pd
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, '/mnt/project-files/shared-data'); import lccache as lc
def strip(d0):
    q = ("SELECT source_id, ra, dec, phot_g_mean_mag, bp_rp, parallax FROM gaiadr3.gaia_source "
         "WHERE 1=CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',90.0,-66.5607,10)) "
         f"AND dec >= {d0} AND dec < {d0 + 1} "
         "AND bp_rp > 1.6 AND phot_g_mean_mag < 15.5 AND parallax > 1")
    for k in range(3):
        try:
            b = requests.get('https://gaia.ari.uni-heidelberg.de/tap/sync', params=dict(REQUEST='doQuery', LANG='ADQL', FORMAT='csv', QUERY=q), timeout=300)
            b.raise_for_status(); return pd.read_csv(io.StringIO(b.text))
        except Exception as e:
            err = e
    raise err
# (one 10-deg cone query was cut by the network proxy; 1-deg declination strips are fast)
with ThreadPoolExecutor(6) as ex:
    g = pd.concat(list(ex.map(strip, range(-77, -56))))
g = g.drop_duplicates('source_id'); g.to_csv('gaia_pre.csv', index=False); print('gaia', len(g), flush=True)
ids = [str(x) for x in g.source_id]
def chunk(c):
    req = {"service": "Mast.Catalogs.Filtered.Tic", "format": "json",
           "params": {"columns": "*", "filters": [{"paramName": "GAIA", "values": c}]}}
    out = json.loads(lc._http("https://mast.stsci.edu/api/v0/invoke", method="POST", data={"request": json.dumps(req)}, allow_404=False))
    assert out.get("status") == "COMPLETE", out.get("msg")
    return out["data"]
with ThreadPoolExecutor(8) as ex:
    rows = [r for part in ex.map(chunk, [ids[i:i + 400] for i in range(0, len(ids), 400)]) for r in part]
r = pd.DataFrame(rows); print('tic rows', len(r))
cols = ['ID','Tmag','Teff','rad','mass','logg','d','lumclass','contratio','disposition','GAIA','ra','dec','Vmag','Kmag','rho','plx','objType']
r = r[cols]
r = r[(r.objType == 'STAR') & (r.Teff >= 2600) & (r.Teff <= 3900) & (r.Tmag < 13) & (r.lumclass == 'DWARF') & (r.rad < 0.7)]
r = r.drop(columns='objType').drop_duplicates('ID')
r.to_csv('tic_raw.csv', index=False); print('TIC dwarfs', len(r))
