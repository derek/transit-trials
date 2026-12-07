"""Not deciding: stars with <= 3 Gaia dips have longer Gaia periods, and a longer period also gives TESS fewer dips to see.
Share with <= 3 Gaia dips by group within Gaia-period bins (data/period_strata.json)."""
import json, pandas as pd
R = pd.read_csv('data/dip_counts.csv'); R['few'] = R.n_dips <= 3
R['Pbin'] = pd.cut(R.gaia_period, [0, 1, 2, 4, 8, 100], labels=['<1 d', '1-2 d', '2-4 d', '4-8 d', '>8 d'])
t = R.groupby(['Pbin', 'tess_dips'], observed=True).few.agg(['sum', 'count']).reset_index()
out = [dict(period=str(a), tess_dips=bool(b), few=int(c), n=int(d)) for a, b, c, d in t.values]
json.dump(out, open('data/period_strata.json', 'w'), indent=1); [print(o) for o in out]
