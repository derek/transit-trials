"""Planted shifts: could s03's sector-shuffle control see a real change in rhythm? Move every eclipse of one sector by
+X minutes (as a third body's light-travel delay or a period jump would), refit, and rerun the same 2000-shuffle test.
Reports, per size X, how often (out of the 4 sectors moved in turn) p < 0.01. Reads data/eclipse_times.json."""
import json, numpy as np
ev = json.load(open('data/eclipse_times.json')); rng = np.random.default_rng(7)
E_ = np.array([e['n'] for e in ev], float); T0 = np.array([e['t'] for e in ev]); S = np.array([e['sig'] for e in ev]); SEC = np.array([e['sector'] for e in ev])
def test(T):
    A = np.vstack([np.ones_like(E_), E_]).T
    c, *_ = np.linalg.lstsq(A / S[:, None], T / S, rcond=None); r = T - A @ c
    sp = lambda lab: np.ptp([np.average(r[lab == k], weights=1 / S[lab == k] ** 2) for k in np.unique(lab)])
    real = sp(SEC); null = np.array([sp(rng.permutation(SEC)) for _ in range(2000)])
    return float(((null >= real).sum() + 1) / 2001)
out = {}
for X in [0.5, 1.0, 2.0, 5.0]:
    ps = []
    for k in np.unique(SEC):
        T = T0.copy(); T[SEC == k] += X / 1440; ps.append(test(T))
    out[str(X)] = dict(p_values=ps, caught=int(sum(p < 0.01 for p in ps)), of=len(ps))
    print(X, 'min:', out[str(X)])
json.dump(out, open('data/sensitivity.json', 'w'), indent=1)
