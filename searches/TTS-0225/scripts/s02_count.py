"""H-0224 test (rule: data/RULE_WRITTEN_FIRST.md). Separate Gaia dips per star = snapshots within half of Gaia's duration of Gaia's
own ephemeris, grouped into dips when more than 1 day apart. Compare the share with <= 3 dips between TESS non-dippers and dippers."""
import json, numpy as np, pandas as pd, pyarrow.parquet as pq
def ci(k, n, method='wilson', z=1.959964):
    if n == 0: return (float('nan'), float('nan'))
    p = k/n; d = 1 + z*z/n; c = (p + z*z/(2*n))/d; h = z*np.sqrt(p*(1-p)/n + z*z/(4*n*n))/d; return (c-h, c+h)
S = pd.read_csv('/home/user/transit-trials/ops/astrobot/dr4_scout/gaia_vs_tess/stars.csv'); S = S[S.clean == True].copy()
L = pd.read_csv('/home/user/transit-trials/ops/astrobot/dr4_scout/gaia_troi_not_on_nasa_toi_lists.csv', dtype={'source_id': str})
S['source_id'] = S.gaia.map(dict(zip(L.gaia_candidate_id, L.source_id.astype('int64'))))
V = pd.read_csv('data/vpt.csv').set_index('source_id'); E = pq.read_table('data/epochs.parquet').to_pandas()
E = E[np.isfinite(E.g_obs_time) & np.isfinite(E.g_flux) & (E.g_flux > 0)]
rows = []
for _, s in S.iterrows():
    e = E[E.source_id == s.source_id]; v = V.loc[s.source_id]
    ph = ((e.g_obs_time - v.transit_reference_time)/v.transit_period + 0.5) % 1 - 0.5
    t = np.sort(e.g_obs_time[np.abs(ph*v.transit_period) <= v.transit_duration/2].values)
    ndip = int(len(t) and 1 + np.sum(np.diff(t) > 1.0))
    rows.append(dict(gaia=s.gaia, tic=s.tic, source_id=s.source_id, n_snapshots=len(e), n_in=len(t), n_dips=ndip,
                     num_in_transit=int(v.num_in_transit), gaia_period=v.transit_period, tess_dips=bool(s.dips_at_gaia_period),
                     light_curve=s.light_curve, G=s.G))
R = pd.DataFrame(rows); R.to_csv('data/dip_counts.csv', index=False)
def share(mask, grp):
    k, n = int((mask & grp).sum()), int(grp.sum()); lo, hi = ci(k, n, method='wilson'); return dict(k=k, n=n, share=k/n, lo=lo, hi=hi)
nd, d = ~R.tess_dips, R.tess_dips; few = R.n_dips <= 3
A, B = share(few, nd), share(few, d)
ratio = A['share']/B['share'] if B['share'] > 0 else float('inf')
res = dict(unmeasured=int((R.n_snapshots == 0).sum()), non_dippers=A, dippers=B, ratio=ratio,
           held_up=bool(ratio >= 1.5 and A['lo'] > B['hi']),
           also_num_in_transit_le3=dict(non_dippers=share(R.num_in_transit <= 3, nd), dippers=share(R.num_in_transit <= 3, d)),
           median_dips=dict(non_dippers=float(R.n_dips[nd].median()), dippers=float(R.n_dips[d].median())),
           dips_hist=dict(non_dippers=R.n_dips[nd].value_counts().sort_index().to_dict(), dippers=R.n_dips[d].value_counts().sort_index().to_dict()),
           n_in_vs_num_in_transit_equal=int((R.n_in == R.num_in_transit).sum()))
json.dump(res, open('data/h0224_result.json', 'w'), indent=1, default=int); print(json.dumps(res, indent=1, default=int))
