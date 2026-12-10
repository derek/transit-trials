"""Separate Gaia dips per star for every vari_planetary_transit row. Same rule as TTS-0225 (snapshots within half of Gaia's duration of
Gaia's own ephemeris; dips more than 1 day apart are separate). Stars with no snapshots read are unmeasured. Also checks the 153
TTS-0225 stars reproduce its counts (known answer)."""
import json, numpy as np, pandas as pd, pyarrow.parquet as pq
V = pd.read_csv('data/vpt.csv'); E = pq.read_table('data/epochs.parquet').to_pandas()
E = E[np.isfinite(E.g_obs_time) & np.isfinite(E.g_flux) & (E.g_flux > 0)]
G = {k: g for k, g in E.groupby('source_id')}
rows = []
for _, v in V.iterrows():
    e = G.get(v.source_id)
    if e is None: rows.append(dict(source_id=v.source_id, n_snapshots=0, n_in=np.nan, n_dips=np.nan, num_in_transit=v.num_in_transit, gaia_period=v.transit_period)); continue
    ph = ((e.g_obs_time - v.transit_reference_time)/v.transit_period + 0.5) % 1 - 0.5
    t = np.sort(e.g_obs_time[np.abs(ph*v.transit_period) <= v.transit_duration/2].values)
    rows.append(dict(source_id=v.source_id, n_snapshots=len(e), n_in=len(t), n_dips=int(len(t) and 1 + np.sum(np.diff(t) > 1.0)),
                     num_in_transit=v.num_in_transit, gaia_period=v.transit_period))
R = pd.DataFrame(rows); R.to_csv('data/dip_counts.csv', index=False)
M = R[R.n_snapshots > 0]
def ci(k, n, z=1.959964):
    p = k/n; d = 1 + z*z/n; c = (p + z*z/(2*n))/d; h = z*np.sqrt(p*(1-p)/n + z*z/(4*n*n))/d; return [c-h, c+h]
old = pd.read_csv('../TTS-0225/data/dip_counts.csv', dtype={'source_id': 'int64'}); m = old.merge(R, on='source_id', suffixes=('_old', ''))
res = dict(stars=len(R), unmeasured=int((R.n_snapshots == 0).sum()), measured=len(M),
           dips_hist=M.n_dips.value_counts().sort_index().to_dict(),
           le3=dict(k=int((M.n_dips <= 3).sum()), n=len(M), range95=ci(int((M.n_dips <= 3).sum()), len(M))),
           eq3=dict(k=int((M.n_dips == 3).sum()), n=len(M), range95=ci(int((M.n_dips == 3).sum()), len(M))),
           zero_dips=int((M.n_dips == 0).sum()), median_dips=float(M.n_dips.median()),
           snapshots_median=float(M.n_snapshots.median()),
           known_answer=dict(n=len(m), identical=int((m.n_dips_old == m.n_dips).sum())))
json.dump(res, open('data/result.json', 'w'), indent=1, default=int); print(json.dumps(res, indent=1, default=int))
