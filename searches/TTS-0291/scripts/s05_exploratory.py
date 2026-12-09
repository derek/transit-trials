"""EXPLORATORY, NOT IN THE FROZEN PLAN (done after the main fit showed a poor null fit): can stars + tide alone fit if the INITIAL
separation distribution is allowed one break (slope alpha1 below a_break, alpha2 above)? Shows whether the dark-object fit is unique."""
import sys, json, itertools
import numpy as np
sys.path.insert(0, '.')
import disrupt as D
import importlib.util
spec = importlib.util.spec_from_file_location('f', 's03_fit.py'); f = importlib.util.module_from_spec(spec); spec.loader.exec_module(f)
N = f.counts(f.clean); C, F = f.nuisance(False)
out = {}
for tag, rs in [('rho_star_0.02', 0.02), ('rho_star_0.1', 0.1)]:
    a0, sv, s = D.simulate(60000, 10, rs, 0, 0, 100, 1.2, 77)
    ok = sv & (s >= f.EDGES[0]) & (s < f.EDGES[-1]); b = np.digitize(s[ok], f.EDGES) - 1
    best = None
    for a1, a2, ab in itertools.product(np.arange(1.0, 2.01, 0.1), np.arange(1.0, 3.01, 0.2), [1e4, 1.5e4, 2e4, 3e4, 5e4]):
        w = np.where(a0 < ab, a0 ** (1 - a1), ab ** (a2 - a1) * a0 ** (1 - a2))
        I = np.bincount(b, weights=w[ok], minlength=6)[:6] / w.sum()
        d, _, mu = f.fit(N, C, F, I[None, :]) if False else (None, None, None)
        X = C * I
        A = max((N.sum() - F.sum()) / X.sum(), 1e-30)
        for _ in range(40):
            mu = A * X + F; g = ((N / mu - 1) * X).sum(); h = -(N * X ** 2 / mu ** 2).sum(); A = max(A - g / min(h, -1e-30), 1e-30)
        mu = A * X + F; d = float(f.deviance(N, mu))
        if best is None or d < best[0]:
            best = (d, float(a1), float(a2), float(ab), (N - mu) / np.sqrt(mu))
    out[tag] = {'deviance': best[0], 'alpha1': best[1], 'alpha2': best[2], 'a_break_AU': best[3], 'resid_sigma': np.round(best[4], 2).tolist(), 'free_parameters': 4}
    print(tag, out[tag])
json.dump(out, open('../data/exploratory_broken_slope.json', 'w'), indent=1)
