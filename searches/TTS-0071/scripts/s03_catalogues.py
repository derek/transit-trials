"""Cheap catalogue cross-checks for every sample star (before any vetting): TESS EB catalogue (Prsa+2022 TIC list
used by TTS-0001), TOI/CTOI/SPOC TCE (known.for_star, periods compared at n/m up to 10), VSX within 120",
Gaia DR3 eclipsing-binary table within 120" (lccache.gaia_eb_cone). An outage is written as UNMEASURED.
Writes data/catalogues.csv and data/catalogue_fetched.json."""
import os, sys, json, traceback
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools')); sys.path.insert(0, '/mnt/project-files/shared-data')
import numpy as np, pandas as pd
import lccache as lc
from transit import known

s = pd.read_csv(os.path.join(HERE, '..', 'data/sample.csv'))
ebs = set(int(x) for x in open(os.path.join(ROOT, 'searches/TTS-0001/data/tessebs_tic.txt')).read().split() if x.strip().isdigit())
rows = []
for r in s.itertuples():
    out = dict(tic=r.tic, in_tess_eb_cat=int(r.tic) in ebs)
    try:
        k = known.for_star(int(r.tic))
        out['known_periods'] = ';'.join(f'{p:.5f}' for p in k.get('known_periods', []))
        out['tce_periods'] = ';'.join(f'{p:.5f}' for p in k.get('tce_periods', []))
        out['known_status'] = 'measured'
    except Exception as e:
        out['known_status'] = f'UNMEASURED {type(e).__name__}: {e}'[:200]
    try:
        v = lc.vsx_cone(tic=int(r.tic), ra=r.ra, dec=r.dec, radius_arcsec=120)
        out['vsx_n'] = len(v)
        if len(v):
            v = v.copy()
            sep = 3600 * np.degrees(np.arccos(np.clip(np.sin(np.radians(v.dec)) * np.sin(np.radians(r.dec)) +
                  np.cos(np.radians(v.dec)) * np.cos(np.radians(r.dec)) * np.cos(np.radians(v.ra - r.ra)), -1, 1)))
            v = v.assign(sep=sep).sort_values('sep')
            out['vsx'] = ' | '.join(f"{a['name']} [{a['variability_type']}] P={a['period']} sep={a['sep']:.0f}\"" for a in v.to_dict('records')[:5])
        out['vsx_status'] = 'measured'
    except Exception as e:
        out['vsx_status'] = f'UNMEASURED {type(e).__name__}: {e}'[:200]
    try:
        g = lc.gaia_eb_cone(tic=int(r.tic), ra=r.ra, dec=r.dec, radius_arcsec=120)
        out['gaia_eb_n'] = len(g)
        if len(g):
            same = g[g['source_id'].astype('int64') == int(r.source_id)] if 'source_id' in g else g.iloc[:0]
            out['gaia_eb_self'] = len(same) > 0
            out['gaia_eb'] = ' | '.join(f"{a.get('source_id')} P={1/a['frequency'] if a.get('frequency') else np.nan:.5f} G={a['phot_g_mean_mag']:.1f} sep={a['sep']:.0f}\"" for a in g.to_dict('records')[:5])
        out['gaia_eb_status'] = 'measured'
    except Exception as e:
        out['gaia_eb_status'] = f'UNMEASURED {type(e).__name__}: {e}'[:200]
    rows.append(out); print(out, flush=True)
pd.DataFrame(rows).to_csv(os.path.join(HERE, '..', 'data/catalogues.csv'), index=False)
try:
    json.dump(known.fetched(), open(os.path.join(HERE, '..', 'data/catalogue_fetched.json'), 'w'), indent=1, default=str)
except Exception as e:
    print('fetched() failed', e)
