"""Step 2 of tic_select.py, run 2026-11-26 17:05Z when MAST answered ~130 s per 100-id request.
To keep within the time box, the 7,614 Gaia sources are first narrowed with a generous Gaia-only cut that
keeps every star the TIC cuts could keep: predicted TESS mag (Stassun et al. 2019 Gaia colour relation) < 13.5
(TIC cut 13.0, 0.5 mag margin), absolute G > 6.5 (dwarfs), bp_rp > 1.7. Then TIC rows by Gaia id in chunks
of 100 with 4 workers, then the same TIC cuts as the north-pole run."""
import json, sys, numpy as np, pandas as pd
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, '/mnt/project-files/shared-data'); import lccache as lc
g = pd.read_csv('gaia_pre.csv.gz')
c = g.bp_rp.clip(upper=3.0)
T = g.phot_g_mean_mag - 0.00522555*c**3 + 0.0891337*c**2 - 0.633923*c + 0.0324473
MG = g.phot_g_mean_mag + 5*np.log10(g.parallax/100)
g = g[(T < 13.5) & (MG > 6.5) & (g.bp_rp > 1.7)]; print('gaia narrowed', len(g), flush=True)
ids = [str(x) for x in g.source_id]
def chunk(c):
    req = {"service": "Mast.Catalogs.Filtered.Tic", "format": "json",
           "params": {"columns": "*", "filters": [{"paramName": "GAIA", "values": c}]}}
    for k in range(3):
        try:
            out = json.loads(lc._http("https://mast.stsci.edu/api/v0/invoke", method="POST", data={"request": json.dumps(req)}, allow_404=False))
            assert out.get("status") == "COMPLETE", out.get("msg")
            print('chunk ok', len(out['data']), flush=True); return out["data"]
        except Exception as e:
            print('retry', k, e, flush=True); err = e
    raise err
with ThreadPoolExecutor(4) as ex:
    rows = [r for part in ex.map(chunk, [ids[i:i + 100] for i in range(0, len(ids), 100)]) for r in part]
r = pd.DataFrame(rows); print('tic rows', len(r))
r.to_csv('tic_all_rows.csv.gz', index=False)
cols = ['ID','Tmag','Teff','rad','mass','logg','d','lumclass','contratio','disposition','GAIA','ra','dec','Vmag','Kmag','rho','plx','objType']
r = r[cols]
r = r[(r.objType == 'STAR') & (r.Teff >= 2600) & (r.Teff <= 3900) & (r.Tmag < 13) & (r.lumclass == 'DWARF') & (r.rad < 0.7)]
r = r.drop(columns='objType').drop_duplicates('ID')
r.to_csv('tic_raw.csv', index=False); print('TIC dwarfs', len(r))
