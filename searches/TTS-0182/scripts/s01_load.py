"""Load Carousel's DR4 epoch astrometry (read from ESA bulk Parquet; DataLink gave no reply) and reduce it to one
along-scan point per Gaia pass, via ops/gaia-dr4/scripts/bh_gb5.py (same recipe as Gaia's own weights)."""
import sys, numpy as np, pyarrow.parquet as pq, json
sys.path.insert(0, '/home/user/transit-trials/ops/gaia-dr4/scripts')
import bh_gb5 as G
t = pq.read_table(sys.argv[1]).to_pylist()
print(len(t), 'passes')
r = t[0]
for k in ('obs_time_tcb','obs_time_bary_corr','scan_pos_angle','parallax_factor_al','centroid_pos_al','centroid_pos_error_al','used_by_agis_al','agis_source_excess_noise'):
    print(k, r[k])
rows = []
for r in t:
    r = {k: (np.array(v, float) if isinstance(v, list) and k != 'used_by_agis_al' else v) for k, v in r.items()}
    u = np.asarray(r['used_by_agis_al'], bool)
    for k in ('scan_pos_angle', 'parallax_factor_al'):
        v = np.atleast_1d(np.asarray(r[k], float))
        r[k] = float(np.mean(v[u]) if (v.size == u.size and u.any()) else np.mean(v))
    rows.append(r)
d = G.transits_from_epoch_astrometry(rows)           # with Gaia's excess noise (conservative)
for r in rows: r['agis_source_excess_noise'] = 0.0
d0 = G.transits_from_epoch_astrometry(rows)          # CCD errors only
np.savez(sys.argv[2].replace('.npz', '_noexs.npz'), **d0)
print('noexs sig', d0['sig'].min(), d0['sig'].max())
print({k: (v.shape, float(v.min()), float(v.max())) for k, v in d.items()})
np.savez(sys.argv[2], **d)
