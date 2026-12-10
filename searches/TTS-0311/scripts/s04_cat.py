"""Cheap catalogue checks per sample star: TESS EB catalogue (Prsa+2022 TIC list, TTS-0001 copy), TOI/CTOI/SPOC TCE
(known.for_star), VSX within 120", Gaia DR3 EB table within 120". Outage -> UNMEASURED."""
import json, numpy as np, pandas as pd
from concurrent.futures import ThreadPoolExecutor
import lccache as lc
from transit import known
s = pd.read_csv('sample.csv'); s = s[s.tic.isin([308778563,408249197,59353779,41087304,289999783,376536750,140350936])]; s['tic']=s.tic.astype(int)
ebs = set(int(x) for x in open('/home/user/transit-trials/searches/TTS-0001/data/tessebs_tic.txt').read().split() if x.strip().isdigit())
def job(r):
    out = dict(tic=r.tic, in_tess_eb_cat=int(r.tic) in ebs)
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
                    ra, dec = r.tic_ra, r.tic_dec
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
pd.DataFrame(rows).to_csv('catalogues.csv', index=False)
try: json.dump(known.fetched(), open('catalogue_fetched.json', 'w'), indent=1, default=str)
except Exception as e: print('fetched() failed', e)
print('done')
