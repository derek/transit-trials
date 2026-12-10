"""Control for kappa (addendum 1): replace each pair's second star by a star of another pair (same sample, same separation group) with G within 0.1 mag
(chosen at random among the nearest 20 in G, different pair), so any excess caused only by both stars being similar in brightness (orbit finding depends on
G) appears in the shuffled pairs too. Usage: s06_shuffle.py <repo root> <slow star list parquet> -> ../data/kappa_shuffle.json"""
import sys, json
import numpy as np, pandas as pd
ROOT, SLOW = sys.argv[1], sys.argv[2]; rng = np.random.default_rng(3030)
EDGES = [0, 3000, 5000, 10000, 30000, 1e9]; NAMES = ['<3k', '3k-5k', '5k-10k', '10k-30k', '>=30k']
gs = {'fast': pd.read_csv('../data/fast_positions.csv').set_index('source_id').phot_g_mean_mag,
      'slow': pd.read_parquet(SLOW, columns=['source_id', 'phot_g_mean_mag']).drop_duplicates('source_id').set_index('source_id').phot_g_mean_mag}
out = {}
for name, f in (('fast', 'TTS-0286'), ('slow', 'TTS-0299')):
    p = pd.read_csv(f'{ROOT}/searches/{f}/data/dr4_pairs.csv'); p = p[p.theta > 4].copy()
    o = set(pd.read_csv(f'../data/orbits_{name}.csv').source_id.astype('int64'))
    p['g2'] = gs[name].reindex(p.id2.values).values; p = p.dropna(subset=['g2']); rows = []
    for lo, hi, nm in zip(EDGES[:-1], EDGES[1:], NAMES):
        q = p[(p.sep_au >= lo) & (p.sep_au < hi)].reset_index(drop=True); n = len(q)
        order = np.argsort(q.g2.values); rank = np.empty(n, int); rank[order] = np.arange(n)
        a = q.id1.isin(o).values; b = q.id2.isin(o).values
        ks = []
        for _ in range(200):
            j = np.clip(rank + rng.integers(-10, 11, n), 0, n - 1); k2 = order[j]
            bad = k2 == np.arange(n); k2[bad] = order[np.clip(rank[bad] + 1, 0, n - 1)]
            b2 = b[k2]; P = (a & b2).mean(); pp = (a.mean() + b2.mean()) / 2; ks.append(P / pp ** 2)
        rows.append({'group': nm, 'pairs': int(n), 'kappa_shuffled_mean': round(float(np.mean(ks)), 2), 'kappa_shuffled_95': [round(float(np.percentile(ks, 2.5)), 2), round(float(np.percentile(ks, 97.5)), 2)]})
    out[name] = rows; print(name); [print('  ', r) for r in rows]
json.dump(out, open('../data/kappa_shuffle.json', 'w'), indent=1)
