"""Step 7: apply cheap gates S1 (box length), S0r (dip/bump), S2 (sector dominance) identically to real and
upside-down peaks; the null's maximum SDE after these gates sets the S0 cutoff. Usage: s07_gates_apply.py A [B ...]"""
import sys, os, numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import sdgates as g
RATIO_CUT, DOM_CUT = 3.0, 0.6
def apply(p):
    rows = []
    for r in p.itertuples():
        res = [('S1_width', g.g_width(r.width_min, r.P)), ('S0r_dipbump', g.g_dipbump(r.Q, getattr(r, 'Q_other', None), RATIO_CUT)),
               ('S2_sector_dominance', g.g_sector_dominance(r.persec, DOM_CUT))]
        ff = g.first_fail(res)
        rows.append(dict(first_fail=ff[0] if ff else '', ff_outcome=ff[1] if ff else 'pass',
                         ratio=res[1][1][1], dom=res[2][1][1]))
    return pd.concat([p.reset_index(drop=True), pd.DataFrame(rows)], axis=1)
if __name__ == '__main__':
    tags = sys.argv[1:]
    p = pd.concat([pd.read_csv(f'results/{t}_peaks.csv') for t in tags])
    a = apply(p); a.to_csv('results/gated_' + '_'.join(tags) + '.csv', index=False)
    f = a[(a.kind == 'flip') & (a.ff_outcome == 'pass')]; r = a[(a.kind == 'real') & (a.ff_outcome == 'pass')]
    print('first-fail counts:\n', a.groupby(['kind', 'first_fail', 'ff_outcome']).size())
    print('null after gates: n', len(f), 'max SDE', f.sde.max(), ' top:\n', f.sort_values('sde').tail(8)[['tic', 'P', 'sde', 'ratio', 'dom', 'nsec', 'width_min']])
    cut = f.sde.max()
    print('real above null max:', (r.sde > cut).sum(), ' stars', r[r.sde > cut].tic.nunique())
    print(r[r.sde > cut].sort_values('sde', ascending=False).drop_duplicates('tic')[['tic', 'rank', 'P', 'sde', 'ratio', 'dom', 'nsec', 'width_min', 'smax']].to_string())
