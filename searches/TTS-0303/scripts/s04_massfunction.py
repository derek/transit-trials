"""PLAN.md step 5(b): Gaia's mass_function column is empty for these solutions, so it is computed from the spectroscopic orbit where one exists:
f = 1.0361e-7 (1-e^2)^1.5 K1^3 P  (K1 in km/s, P in days, f in solar masses). Rows without K1 are unmeasured for this lead."""
import pandas as pd, numpy as np, json
out = {}
for s in ('fast', 'slow'):
    o = pd.read_csv(f'../data/orbits_{s}.csv')
    for c in ('period', 'eccentricity', 'semi_amplitude_primary', 'significance', 'gof'): o[c] = pd.to_numeric(o[c], errors='coerce')
    o['f'] = 1.0361e-7 * (1 - o.eccentricity ** 2) ** 1.5 * o.semi_amplitude_primary ** 3 * o.period
    k = o.dropna(subset=['f']); h = k[k.f > 0.5]
    out[s] = {'rows_with_K1': int(len(k)), 'f_gt_0.5': int(h.source_id.nunique()), 'of_which_sig_ge_20': int((h.significance >= 20).sum())}
    h.sort_values('f', ascending=False).head(15).to_csv(f'../data/massfunction_top_{s}.csv', index=False)
print(out); json.dump(out, open('../data/massfunction.json', 'w'))
