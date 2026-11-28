"""Sensitivity tests. Each refit starts AWAY from the best fit (m3 x1.3, P2 +15 d, e2 -0.08, i2 +8 deg, O2 +10 deg),
and we report how far each parameter moved from that start (a result identical to the start is 'unmeasured').
Variants: star masses +-1 sigma (Triaud et al. 2017), times only (no depth/b data), no second eclipses,
no 30-minute (2018-19) eclipses, eclipse times re-measured with a wider window (1.6 eclipse widths)."""
import os
import sys, json, numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fit2
from fit2 import load_data, make_resid, lsq, W
from dyn import NAMES
best = np.array(json.load(open(W + 'best.json')))
def moved(p):
    q = p.copy(); q[5] *= 1.3; q[6] += 15; e = q[8] ** 2 + q[9] ** 2; f = np.sqrt(max(e - 0.08, 0.01) / e); q[8] *= f; q[9] *= f
    q[10] += 8; q[11] += 10; return q
start = moved(best)
def summarize(name, q, D, extra=None):
    p = q.x; e2 = p[8] ** 2 + p[9] ** 2; e2s = start[8] ** 2 + start[9] ** 2
    row = dict(test=name, p=json.dumps(list(map(float, p))), chi2=float(2 * q.cost), n=int(len(D['T']) + D['np_']), P2=p[6], e2=e2, m3=p[5], i2=p[10], O2=p[11],
               moved_P2=p[6] - start[6], moved_m3=p[5] - start[5], moved_e2=e2 - e2s,
               unmeasured=bool(abs(p[6] - start[6]) < 0.5 and abs(p[5] - start[5]) < 0.01))
    if extra: row.update(extra)
    print(json.dumps({k: (round(v, 4) if isinstance(v, float) else v) for k, v in row.items()}), flush=True); return row
rows = []
D = load_data()
rows.append(summarize('baseline (moved start)', lsq(make_resid(D, dt=0.05), start, 300), D))
for m1, m2, lab in ((1.34, 0.432, 'F star 1.34 Msun'), (1.56, 0.432, 'F star 1.56 Msun'), (1.45, 0.372, 'red dwarf 0.372 Msun'), (1.45, 0.492, 'red dwarf 0.492 Msun')):
    rows.append(summarize(lab, lsq(make_resid(D, dt=0.05, m1=m1, m2=m2), start, 300), D, dict(m1=m1, m2=m2)))
rows.append(summarize('times only (no b)', lsq(make_resid(D, dt=0.05, use_b=False), start, 300), dict(D, np_=0)))
Dn = dict(D); keep = D['kind'] == 'p'
Dn = dict(kk=D['kk'][keep], kind=D['kind'][keep], T=D['T'][keep], eT=D['eT'][keep], B=D['B'], eB=D['eB'], np_=D['np_'])
rows.append(summarize('no second eclipses', lsq(make_resid(Dn, dt=0.05), start, 300), Dn))
P = pd.read_csv(W + 'fit_data.csv'); old = P.k.values < 40
Dd = load_data(drop=tuple(P.k.values[old]))
rows.append(summarize('no 2018-19 (30-min) eclipses', lsq(make_resid(Dd, dt=0.05), start, 300), Dd))
# wider timing window
Pw = pd.read_csv(W + 'eclipse_times_all_win1.6.csv'); a = P.merge(Pw[['src', 'k', 'T']], on=['src', 'k'], suffixes=('', '_w'))
Dw = dict(D); Tw = D['T'].copy(); mp = dict(zip(a.k, a['T_w']))
for i, (k, kd) in enumerate(zip(D['kk'] + 74, D['kind'])):
    if kd == 'p' and k in mp: Tw[i] = mp[k]
Dw['T'] = Tw
rows.append(summarize('wider timing window', lsq(make_resid(Dw, dt=0.05), start, 300), Dw, dict(max_time_change_min=float(np.max(np.abs(Tw - D['T'])) * 1440))))
pd.DataFrame(rows).to_csv(W + 'sensitivity.csv', index=False)
