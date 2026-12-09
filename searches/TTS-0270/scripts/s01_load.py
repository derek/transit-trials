"""Load Trinity's DR4 epoch astrometry (CSV saved by TTS-0168, same Gaia DR4 table) -> one along-scan point per pass.
Uses the recipe in ops/gaia-dr4/scripts/bh_gb5.py. Writes data/trinity_pass.npz (CCD errors + Gaia excess noise) and
data/trinity_pass_noexs.npz (CCD errors only)."""
import sys, ast, numpy as np, pandas as pd
sys.path.insert(0, '/home/user/transit-trials/ops/gaia-dr4/scripts')
import bh_gb5 as G
df = pd.read_csv('/home/user/transit-trials/searches/TTS-0168/data/dr4_epoch_astrometry_5280249737354083200.csv')
print(len(df), 'passes in the table')
def tup(s):
    if isinstance(s, str) and s.startswith('('):
        return np.array([float(x) if x.strip().lower() != 'nan' else np.nan for x in s.strip('()').split(',') if x.strip()], float)
    return np.atleast_1d(float(s))
rows = []
for r in df.to_dict('records'):
    o = dict(r)
    for k in ('obs_time_tcb', 'centroid_pos_al', 'centroid_pos_error_al', 'scan_pos_angle', 'parallax_factor_al'):
        o[k] = tup(r[k])
    o['used_by_agis_al'] = np.array([x.strip().lower() == 'true' for x in r['used_by_agis_al'].strip('()').split(',') if x.strip()]) if isinstance(r['used_by_agis_al'], str) else np.atleast_1d(bool(r['used_by_agis_al']))
    u = o['used_by_agis_al']
    for k in ('scan_pos_angle', 'parallax_factor_al'):
        v = o[k]; o[k] = float(np.mean(v[u]) if (v.size == u.size and u.any()) else np.mean(v))
    rows.append(o)
d = G.transits_from_epoch_astrometry(rows)
for o in rows: o['agis_source_excess_noise'] = 0.0
d0 = G.transits_from_epoch_astrometry(rows)
np.savez('../data/trinity_pass.npz', **d); np.savez('../data/trinity_pass_noexs.npz', **d0)
print('passes used', len(d['t']), 'time span yr', (d['t'].max()-d['t'].min())/365.25, 'sig range', d['sig'].min(), d['sig'].max(), 'noexs', d0['sig'].min(), d0['sig'].max())
