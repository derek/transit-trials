"""How much of each companion's orbit TESS watched: fold the good TESS times at the Gaia period and count
the fraction of orbital phase (in bins one transit-duration wide) that has data. Expected number of
transiting companions TESS could have caught = sum over stars of (geometric transit chance R*/a) x coverage.
For orbits whose Gaia inclination is known, also report |i - 90|.   cd data && python3 ../scripts/s05_coverage.py"""
import sys, os, json, glob
sys.path.insert(0, os.environ.get('TT_TOOLS', '/home/user/transit-trial/tools'))
import numpy as np, pandas as pd
from transit import data
G, MS, RS, AU = 6.674e-11, 1.989e30, 6.957e8, 1.496e11
S = pd.read_csv('sample_all.csv').drop_duplicates('source_id').drop_duplicates('tic')
R = {}
for f in sorted(glob.glob('run/search_*.jsonl')):
    for l in open(f):
        r = json.loads(l); R[r['tic']] = r
rows = []
for s in S.itertuples():
    r = R.get(int(s.tic), {})
    Rs = s.rad if s.rad == s.rad else s.M1
    a = (G * s.M1 * MS * (s.period * 86400) ** 2 / (4 * np.pi ** 2)) ** (1 / 3)
    ptr = Rs * RS / a
    dur = s.period / np.pi * ptr                       # central-transit duration, days
    cov = np.nan
    if 'dip' in r:
        L = data.load(int(s.tic)); g = data.good(L)
        ph = (L['t'][g] % s.period) / s.period
        nb = max(int(np.ceil(1 / (dur / s.period))), 1)
        cov = len(np.unique(np.floor(ph * nb))) / nb
    rows.append(dict(tic=int(s.tic), source_id=s.source_id, P=s.period, M2_mjup=s.M2_mjup, inc=s.inc_deg,
                     Tmag=s.Tmag, a_au=a / AU, p_transit=ptr, dur_h=dur * 24, coverage=cov,
                     depth_1rj=(0.10045 / Rs) ** 2 if Rs == Rs else np.nan, measured='dip' in r))
C = pd.DataFrame(rows)
C.to_csv('coverage.csv', index=False)
m = C[C.measured]
print('stars', len(C), 'with TESS-SPOC data', len(m))
print('expected transiting in sample (isotropic):', round(C.p_transit.sum(), 2))
print('expected caught by TESS (isotropic x coverage):', round((m.p_transit * m.coverage).sum(), 3))
print('median coverage', round(m.coverage.median(), 3))
