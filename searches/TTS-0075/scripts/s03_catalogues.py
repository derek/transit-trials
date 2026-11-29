"""TTS-0075 step 3: cheap catalogue look-ups for every sample star, before vetting: TOI/CTOI/SPOC TCE periods
(known.for_star), VSX within 120", Gaia DR3 eclipsing-binary table within 120". Outages -> UNMEASURED."""
import os, sys, json
sys.path.insert(0, '/home/user/transit-trials/tools'); sys.path.insert(0, '/mnt/project-files/shared-data')
import numpy as np, pandas as pd
import lccache as lc
from transit import known
s = pd.read_csv('targets.csv')
rows = []
def sep(ra, dec, r):
    return 3600 * np.degrees(np.arccos(np.clip(np.sin(np.radians(dec)) * np.sin(np.radians(r.dec)) +
        np.cos(np.radians(dec)) * np.cos(np.radians(r.dec)) * np.cos(np.radians(ra - r.ra)), -1, 1)))
for r in s.itertuples():
    out = dict(tic=int(r.tess_id), P1=r.period)
    try:
        k = known.for_star(int(r.tess_id))
        out['known_periods'] = ';'.join(f'{p:.5f}' for p in k.get('known_periods', []))
        out['tce_periods'] = ';'.join(f'{p:.5f}' for p in k.get('tce_periods', []))
        out['known_status'] = 'measured'
    except Exception as e:
        out['known_status'] = f'UNMEASURED {type(e).__name__}: {e}'[:200]
    try:
        v = lc.vsx_cone(tic=int(r.tess_id), ra=r.ra, dec=r.dec, radius_arcsec=120)
        out['vsx_n'] = len(v)
        if len(v):
            v = v.assign(sep=sep(v.ra, v.dec, r)).sort_values('sep')
            out['vsx'] = ' | '.join(f"{a['name']} [{a['variability_type']}] P={a['period']} sep={a['sep']:.0f}\"" for a in v.to_dict('records')[:5])
        out['vsx_status'] = 'measured'
    except Exception as e:
        out['vsx_status'] = f'UNMEASURED {type(e).__name__}: {e}'[:200]
    try:
        g = lc.gaia_eb_cone(tic=int(r.tess_id), ra=r.ra, dec=r.dec, radius_arcsec=120)
        out['gaia_eb_n'] = len(g)
        if len(g):
            out['gaia_eb'] = ' | '.join(f"{a.get('source_id')} P={1/a['frequency'] if a.get('frequency') else np.nan:.5f} G={a['phot_g_mean_mag']:.1f} sep={a['sep']:.0f}\"" for a in g.to_dict('records')[:5])
        out['gaia_eb_status'] = 'measured'
    except Exception as e:
        out['gaia_eb_status'] = f'UNMEASURED {type(e).__name__}: {e}'[:200]
    rows.append(out); print(out['tic'], out.get('known_status'), out.get('vsx_status'), out.get('gaia_eb_status'), flush=True)
pd.DataFrame(rows).to_csv('catalogues.csv', index=False)
json.dump(known.fetched(), open('catalogue_fetched.json', 'w'), indent=1, default=str)
print('CATDONE')
