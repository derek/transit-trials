"""Step 6: injection results through the same gates and cutoff as the real run."""
import sys, os, json, numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import sdgates as g
CUT = float(sys.argv[2]) if len(sys.argv) > 2 else 1354.10
d = pd.read_csv(sys.argv[1] if len(sys.argv) > 1 else 'results/inject_7.csv')
def ok(r):
    if not np.isfinite(getattr(r, 'rec_sde', np.nan)): return 'not found'
    for name, res in (('S1', g.g_width(r.rec_width_min, r.rec_Pfound)), ('S0r', g.g_dipbump(r.rec_Q, r.rec_Q_other, 3.0)),
                      ('S2', g.g_sector_dominance(r.rec_persec, 0.6)), ('S0', g.g_sde(r.rec_sde, CUT))):
        if res[0] != 'pass': return f'{name} {res[0]}'
    return 'pass'
d['outcome'] = [ok(r) for r in d.itertuples()]
d['found'] = d.rec_sde.notna(); d['passed'] = d.outcome == 'pass'
print('cutoff', CUT, ' n', len(d), ' found', d.found.sum(), ' passed', d.passed.sum())
print(d.groupby('rp_re').agg(n=('found', 'size'), found=('found', 'sum'), passed=('passed', 'sum'), depth=('depth', 'median')).to_string())
d['Pbin'] = pd.cut(d.P, [0.05, 0.2, 1, 5])
print(d.groupby('Pbin', observed=True).agg(n=('found', 'size'), found=('found', 'sum'), passed=('passed', 'sum')).to_string())
print(d.outcome.str.split().str[0].value_counts().to_string())
d.to_csv(sys.argv[1].replace('.csv', '_eval.csv') if len(sys.argv) > 1 else 'results/inject_7_eval.csv', index=False)
