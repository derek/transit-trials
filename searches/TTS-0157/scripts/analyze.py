"""Summarise the TTVFast fits: which companion periods/masses fit, which the speed and Gaia limits exclude,
and when the next dips should come under the fitting solutions."""
import json, sys, numpy as np
sys.argv = [sys.argv[0], 'searches/TTS-0138/timing/data/times.json'] + sys.argv[1:]
import ttvgrid as g
from ttvfast import models
import ttvfast
which, MS = sys.argv[2], float(sys.argv[3])
G = json.load(open(f'searches/TTS-0157/data/grid_{which}_{MS}.json'))
THR = 9.49   # chi2 for 4 degrees of freedom at p = 0.05 (six times, two straight-line numbers)
ME, MJ = g.ME, g.MJ
def K(m_earth, P, e):  # m/s, edge-on
    return 28.43 * (m_earth * ME / MJ) * (P / 365.25) ** (-1 / 3) * MS ** (-2 / 3) / np.sqrt(1 - e ** 2)
def alpha_mas(m_earth, P, plx=26.445):
    a = (P / 365.25) ** (2 / 3) * MS ** (1 / 3)
    return m_earth * ME / MS * a * plx
rows = []
for b in G['bins']:
    good = np.array(b['good']) if b['good'] else np.zeros((0, 8))
    good = good[good[:, 7] < THR] if len(good) else good
    r = dict(lo=round(b['lo'], 2), hi=round(b['hi'], 2), best_chi2=round(b['chi2'], 2), n_fit=len(good))
    if len(good):
        m = 10 ** good[:, 0]; k = K(m, good[:, 1], good[:, 2])
        r.update(m_earth_min=round(float(m.min()), 2), m_earth_max=round(float(m.max()), 1),
                 m_earth_best=round(float(10 ** b['x'][0]), 2), e_c_range=[round(float(good[:, 2].min()), 2), round(float(good[:, 2].max()), 2)],
                 K_ms_range=[round(float(k.min()), 2), round(float(k.max()), 1)],
                 n_ok_rv=int(np.sum(k < 78)), n_ok_gaia_rv=int(np.sum(k < 450)))
    rows.append(r)
json.dump(dict(which=which, M_star=MS, chi2_threshold=THR, rv_limit_ms=78, rows=rows), open(f'searches/TTS-0157/data/summary_{which}_{MS}.json', 'w'), indent=1)
for r in rows: print(r)
