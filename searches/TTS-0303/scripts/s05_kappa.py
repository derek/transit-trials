"""PLAN_ADDENDUM_1.md: quadruple excess kappa by separation group. Usage: s05_kappa.py <repo root>  -> ../data/kappa.json"""
import sys, json
import numpy as np, pandas as pd
ROOT = sys.argv[1]; rng = np.random.default_rng(303)
EDGES = [0, 3000, 5000, 10000, 30000, 1e9]; NAMES = ['<3k', '3k-5k', '5k-10k', '10k-30k', '>=30k']
out = {}
for name, f in (('fast', 'TTS-0286'), ('slow', 'TTS-0299')):
    p = pd.read_csv(f'{ROOT}/searches/{f}/data/dr4_pairs.csv'); p = p[p.theta > 4]
    o = set(pd.read_csv(f'../data/orbits_{name}.csv').source_id.astype('int64'))
    a = p.id1.isin(o).values; b = p.id2.isin(o).values; rows = []
    for lo, hi, nm in zip(EDGES[:-1], EDGES[1:], NAMES):
        m = ((p.sep_au >= lo) & (p.sep_au < hi)).values; x, y = a[m], b[m]; n = len(x)
        def kap(ix):
            P = (x[ix] & y[ix]).mean(); q = (x[ix].mean() + y[ix].mean()) / 2; return P / q ** 2 if q > 0 else np.nan
        k0 = kap(np.arange(n)); bs = [kap(rng.integers(0, n, n)) for _ in range(2000)]
        rows.append({'group': nm, 'pairs': int(n), 'one_or_more_orbit_stars': int((x | y).sum()), 'both': int((x & y).sum()),
                     'p_star': round(float((x.mean() + y.mean()) / 2), 4), 'kappa': round(float(k0), 2),
                     'kappa_95': [round(float(np.nanpercentile(bs, 2.5)), 2), round(float(np.nanpercentile(bs, 97.5)), 2)]})
    out[name] = rows
json.dump(out, open('../data/kappa.json', 'w'), indent=1)
for k, v in out.items():
    print(k)
    for r in v: print('  ', r)
