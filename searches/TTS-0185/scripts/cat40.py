"""Cheap catalogue checks per sample star: TESS EB catalogue (Prsa+2022 TIC list, TTS-0001 copy), TESS Ten Thousand vetted
EBs (Kostov+2025 table3) and the SuperWASP false-positive catalogue (both by TIC / position, never by period alone, via
tools/gaia_edgeon/helpers.py, fixed 5 Dec 2026), TOI/CTOI/SPOC TCE (known.for_star), VSX within 120". Outage -> UNMEASURED."""
import json, numpy as np, pandas as pd
from concurrent.futures import ThreadPoolExecutor
import lccache as lc
import sys; import os; sys.path.insert(0, os.path.join(os.environ.get('TT_REPO', '/home/user/transit-trials'), 'tools', 'gaia_edgeon'))  # TT_REPO = your clone of derek/transit-trials
import helpers as gh
from transit import known
s = pd.read_csv('sample.csv'); s = s[s.tic.isin(pd.read_csv('matches.csv').query('not invert').tic)]
ebs = set(int(x) for x in open('/home/user/transit-trials/searches/TTS-0001/data/tessebs_tic.txt').read().split() if x.strip().isdigit())
def job(r):
    out = dict(tic=r.tic, in_tess_eb_cat=int(r.tic) in ebs)
    out.update(gh.known_eb_lists(int(r.tic), r.ra, r.dec, getattr(r, 'pmra', 0.0), getattr(r, 'pmdec', 0.0)))
    try:
        k = known.for_star(int(r.tic))
        out['known_periods'] = ';'.join(f'{p:.5f}' for p in k.get('known_periods', []))
        out['tce_periods'] = ';'.join(f'{p:.5f}' for p in k.get('tce_periods', []))
        out['known_status'] = 'measured'
    except Exception as e:
        out['known_status'] = f'UNMEASURED {type(e).__name__}: {e}'[:200]
    for name, fn in (('vsx', lc.vsx_cone),):
        try:
            v = fn(tic=int(r.tic), radius_arcsec=120)
            out[name + '_n'] = len(v)
            if len(v):
                if 'sep' not in v:
                    ra, dec = r.ra, r.dec
                    v = v.assign(sep=3600*np.hypot((v.ra-ra)*np.cos(np.radians(dec)), v.dec-dec))
                v = v.sort_values('sep')
                if name == 'vsx':
                    out['vsx'] = ' | '.join(f"{a['name']} [{a['variability_type']}] P={a['period']} sep={a['sep']:.0f}\"" for a in v.to_dict('records')[:5])
                else:
                    out['gaia_eb'] = ' | '.join(f"{a.get('source_id')} P={1/a['frequency'] if a.get('frequency') else np.nan:.5f} G={a.get('phot_g_mean_mag', np.nan):.1f} sep={a['sep']:.0f}\"" for a in v.to_dict('records')[:5])
            out[name + '_status'] = 'measured'
        except Exception as e:
            out[name + '_status'] = f'UNMEASURED {type(e).__name__}: {e}'[:200]
    return out
rows = []
for i, r in enumerate(s.itertuples()):
    rows.append(job(r)); print(i, r.tic, flush=True)
pd.DataFrame(rows).to_csv('catalogues40.csv', index=False)
try: json.dump(known.fetched(), open('catalogue_fetched40.json', 'w'), indent=1, default=str)
except Exception as e: print('fetched() failed', e)
print('done')
