"""Set the SES cutoff (E7) from the upside-down null run after gates E1-E6.
Cutoff = max(null maximum, Gumbel 0.1%-per-survey level) rounded up to 0.1.
Writes calibration/cbp_single_event_v1.yaml (local copy; frozen in the repo case folder)."""
import numpy as np, pandas as pd, json, sys
from scipy.stats import gumbel_r
import search as S

N = pd.read_csv(f'{S.ROOT}/gated_inverted.csv')
ok = N[N.pre_ses == 'pass']
# per-star maximum SES among events that pass E1-E6 (stars with none contribute their floor 5)
M = pd.read_csv(f'{S.ROOT}/meta_inverted.csv')
mx = ok.groupby('tic').ses.max().reindex(M.tic).fillna(5.0).values
loc, scale = gumbel_r.fit(mx)
nstar = len(mx)
# survey-wide 0.1% false-alarm: per-star exceedance p = 1 - (1-0.001)^(1/nstar)
p = 1 - (1 - 0.001) ** (1 / nstar)
g = gumbel_r.ppf(1 - p, loc, scale)
cut = float(np.ceil(max(mx.max(), g) * 10) / 10)
out = dict(null_max=float(mx.max()), gumbel_loc=float(loc), gumbel_scale=float(scale),
           gumbel_0p1pct_survey=float(g), n_stars=int(nstar), cut=cut,
           top_null=ok.sort_values('ses', ascending=False).head(10)[['tic', 'tc', 'h', 'ses']].round(3).to_dict('records'))
json.dump(out, open(f'{S.ROOT}/threshold.json', 'w'), indent=1)
print(json.dumps(out, indent=1))
