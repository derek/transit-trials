"""Step 4 check B follow-up (PLAN.md): slow sample alone, group-like pairs removed, stars-only fit and the dark-object share it allows."""
import json, os, sys
import numpy as np, pandas as pd
from scipy.interpolate import PchipInterpolator
here = os.getcwd(); os.chdir('../../TTS-0299/scripts'); sys.path.insert(0, '.')
import s06_fit as S
os.chdir(here)
gl = pd.read_csv('../data/slow_pairs_group_like.csv')
chk = json.load(open('../data/checks.json'))
fshare = chk['B']['false_pairs_first_star_widest']['share']       # share of false pairs that are group-like (widest bin reference)
P = pd.read_csv('../../TTS-0299/data/dr4_pairs.csv')
drop_ids = set(gl[gl.gl].id1)
P2 = P[~P.id1.isin(drop_ids)]; P2.to_csv('/tmp/slow_nogroup_pairs.csv', index=False)
slow = S.Sample('slow', '../../TTS-0299', '/tmp/slow_nogroup_pairs.csv', 'slow')
# false pairs: group-like false pairs are removed too (chance pairs sit in dense groups); scale the widest coarse bin, the others are tiny
slow.F = slow.F.copy(); slow.F[4:6] *= (1 - fshare)
base = S.Sample('slow', '../../TTS-0299', '../../TTS-0299/data/dr4_pairs.csv', 'slow')
out = {'counts_all': base.N.tolist(), 'counts_without_group_like': slow.N.tolist(), 'removed_pairs_in_bins': int(len(P) - len(P2)), 'false_scale_widest': 1 - fshare}
for tag, s in (('all', base), ('no_group_like', slow)):
    out[tag] = {}
    for env in ['slow', 'slow_rho0.05', 'slow_rho0.2', 'slow_T3', 'slow_T8']:
        I0 = S.T[f'single|{env}|0.0']; d, mu = S.fitA(s.N, s.C, s.F, I0); k = int(np.argmin(d))
        ds = []
        for _ in range(300):
            C, F = s.nuis(True); F = F.copy(); F[4:6] *= ((1 - fshare) if tag == 'no_group_like' else 1)
            Nb = S.rng.poisson(np.maximum((mu[k] - s.F) / s.C * C + F, 0)).astype(float); ds.append(float(S.fitA(Nb, s.C, s.F, I0)[0].min()))
        p = float((np.array(ds) >= d[k]).mean())
        D = []
        for f in S.FG:
            D.append(float(S.fitA(s.N, s.C, s.F, S.T[f'single|{env}|{f}'])[0].min()))
        pc = PchipInterpolator(S.FG, D); xs = np.linspace(0, 1, 2001); v = pc(xs); kk = int(np.argmin(v)); over = np.where((xs > xs[kk]) & (v - v[kk] > 2.71))[0]
        out[tag][env] = {'deviance_stars_only': float(d[k]), 'alpha': float(S.AL1[k]), 'p_bootstrap': p, 'f_best': float(xs[kk]), 'f95_upper': float(xs[over[0]]) if len(over) else None,
                         'resid_sigma': ((s.N - mu[k]) / np.sqrt(np.maximum(mu[k], 1e-9))).round(2).tolist()}
        print(tag, env, round(d[k], 1), 'p', p, 'f95', out[tag][env]['f95_upper'], flush=True)
json.dump(out, open('../data/refit_no_group_like.json', 'w'), indent=1)
print(out['counts_all'], out['counts_without_group_like'])
