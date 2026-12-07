"""Not deciding: is the H-0224 difference just brightness or light-curve type? Share with <= 3 Gaia dips by group, within each
brightness bin and light-curve source (data/strata.json)."""
import json, numpy as np, pandas as pd
R = pd.read_csv('data/dip_counts.csv'); R['few'] = R.n_dips <= 3
R['Gbin'] = pd.cut(R.G, [0, 12.5, 13.0, 13.5, 14.0, 20], labels=['<12.5', '12.5-13.0', '13.0-13.5', '13.5-14.0', '>14.0'])
out = {}
for col in ('Gbin', 'light_curve'):
    t = R.groupby([col, 'tess_dips'], observed=True).few.agg(['sum', 'count']).reset_index()
    out[col] = [dict(group=str(a), tess_dips=bool(b), few=int(c), n=int(d)) for a, b, c, d in t.values]
# few-dip share vs TESS dipping among non-dippers only, and the gaia period
out['median_gaia_period'] = dict(few=float(R.gaia_period[R.few].median()), many=float(R.gaia_period[~R.few].median()))
json.dump(out, open('data/strata.json', 'w'), indent=1); print(json.dumps(out, indent=0))
