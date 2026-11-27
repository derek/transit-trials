"""Step 2 (cheap): what is already known about each star. TOI/CTOI/NASA confirmed/T16 and SPOC TCEs
(tools/transit/known.py), matched to the Gaia period at ratios n/m <= 10; prior verdicts rows."""
import sys, json
sys.path.insert(0, '/mnt/project-files/shared-data'); sys.path.insert(0, '../../tools')
import numpy as np, pandas as pd
import verdicts as vd
from transit import known

s = pd.read_csv('data/sample.csv')
def ratio_match(P, Ps, tol=0.005):
    for Q in Ps or []:
        for n in range(1, 11):
            for m in range(1, 11):
                if abs(P * m / (Q * n) - 1) < tol:
                    return Q, n, m
    return None
rows = []
for r in s.itertuples():
    k = known.for_star(r.tic)
    km = ratio_match(r.transit_period, k['known_periods'])
    tm = ratio_match(r.transit_period, k['tce_periods'])
    rows.append(dict(source_id=r.source_id, tic=r.tic, host=k['host'], names=';'.join(k['names'] or []),
                     known_periods=json.dumps(k['known_periods']), known_match=json.dumps(km),
                     tce_periods=json.dumps(k['tce_periods']), tce_match=json.dumps(tm)))
k = pd.DataFrame(rows)
fx = known.fetched()
json.dump(fx, open('data/known_fetched_utc.json', 'w'), indent=1, default=str)
out = s.merge(k, on=['source_id', 'tic'])
done = vd.checked(list(out.tic))
print("stars with prior verdict rows:", len(done), sorted(done)[:30])
json.dump(sorted(str(x) for x in done), open("data/prior_verdict_stars.json","w"))
out.to_csv('data/sample_known.csv', index=False)
print('fetched', fx)
print('TOI/CTOI/confirmed/T16 host:', int(out.host.sum()), ' period match:', int((out.known_match != 'null').sum()))
print('TCE period match:', int((out.tce_match != 'null').sum()))
print(out.Tmag.describe())
