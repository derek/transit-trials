"""EXPLORATORY (not a frozen-plan rule): the slow sample alone, one starting slope, stars + tide + dark objects: how large a dark-object share f does it allow?
Written after seeing that the slow sample fits with stars only (PLAN.md rule 1). Not a limit under rule 4."""
import json, sys
import numpy as np
from scipy.interpolate import PchipInterpolator
sys.path.insert(0, '.')
import s06_fit as S
fast = S.Sample('fast', '../../TTS-0286', '../../TTS-0286/data/dr4_pairs.csv', 'fast')
slow = S.Sample('slow', '..', '../data/dr4_pairs.csv', 'slow')
out = {}
for env in ['slow', 'slow_rho0.05', 'slow_rho0.2', 'slow_T3', 'slow_T8']:
    D = []
    for f in S.FG:
        d, mu = S.fitA(slow.N, slow.C, slow.F, S.T[f'single|{env}|{f}']); D.append(float(d.min()))
    p = PchipInterpolator(S.FG, D); xs = np.linspace(0, 1, 2001); v = p(xs); k = int(np.argmin(v))
    over = np.where((xs > xs[k]) & (v - v[k] > 2.71))[0]
    out[env] = {'D_by_f': dict(zip(map(str, S.FG), D)), 'f_best': float(xs[k]), 'f95_upper': float(xs[over[0]]) if len(over) else None}
    print(env, out[env]['f_best'], out[env]['f95_upper'], [round(x, 1) for x in D])
# ratio of the widest bin to the three inner-middle bins, fast vs slow (counts, 95% not needed here)
r = lambda s: float(s.N[5] / s.N[2:4].sum())
out['widest_over_middle_ratio'] = {'fast': r(fast), 'slow': r(slow)}
print(out['widest_over_middle_ratio'])
json.dump(out, open('../data/exploratory_slow_alone.json', 'w'), indent=1)
