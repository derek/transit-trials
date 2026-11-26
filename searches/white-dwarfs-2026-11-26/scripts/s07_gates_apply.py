"""Step 7: apply cheap gates W1 (width), W0r (dip/bump), W2 (sector dominance) identically to real
and upside-down peaks; report the null's maximum SDE after the gates."""
import sys, json, numpy as np, pandas as pd, glob
sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__))); import wdgates as g
RATIO_CUT, DOM_CUT = 3.0, 0.6
def sector_dominance(persec):
    d = json.loads(persec); v = np.array([float(x) for x in d.values()])
    v = v[np.isfinite(v)]
    if len(v) < 2: return 'unmeasured', None
    s2 = np.clip(v, 0, None) ** 2
    if s2.sum() <= 0: return 'unmeasured', None
    f = s2.max() / s2.sum(); return ('pass' if f <= DOM_CUT else 'fail'), f
def apply(p):
    rows = []
    for r in p.itertuples():
        res = [('W1_width', g.g_width(r.width_min, r.P)), ('W0r_dipbump', g.g_dipbump(r.Q, r.Q_other, RATIO_CUT)),
               ('W2_sector_dominance', sector_dominance(r.persec))]
        ff = g.first_fail(res)
        rows.append(dict(first_fail=ff[0] if ff else '', ff_outcome=ff[1] if ff else 'pass',
                         ratio=res[1][1][1], dom=res[2][1][1]))
    return pd.concat([p.reset_index(drop=True), pd.DataFrame(rows)], axis=1)
if __name__ == '__main__':
    tags = sys.argv[1:]
    p = pd.concat([pd.read_csv(f'results/{t}_peaks.csv') for t in tags])
    a = apply(p); a.to_csv('results/gated_' + '_'.join(tags) + '.csv', index=False)
    f = a[(a.kind == 'flip') & (a.ff_outcome == 'pass')]; r = a[(a.kind == 'real') & (a.ff_outcome == 'pass')]
    print('first-fail counts:\n', a.groupby(['kind', 'first_fail']).size())
    print('null after gates: n', len(f), 'max SDE', f.sde.max(), ' top:\n', f.sort_values('sde').tail(5)[['tic', 'P', 'sde', 'ratio', 'dom', 'nsec', 'width_min']])
    cut = f.sde.max()
    print('real above null max:\n', r[r.sde > cut].sort_values('sde', ascending=False)[['tic', 'rank', 'P', 'sde', 'ratio', 'dom', 'nsec', 'width_min', 'smax']].to_string())
