"""TTS-0257 s03: reduce the epoch astrometry of both stars to one along-scan point per Gaia pass (CCD errors only, as TTS-0181).
Usage: python3 s03_load.py   -> data/passes_A.npz, passes_B.npz"""
import sys, numpy as np, pyarrow.parquet as pq
sys.path.insert(0, '/home/user/transit-trials/ops/gaia-dr4/scripts')
import bh_gb5 as G
for name, sid in (('A', '1114978698362637312'), ('B', '1114978702659123328')):
    rows = []
    for r in pq.read_table(f'data/EpochAstrometryGoldenSample_{sid}.parquet').to_pylist():
        r = {k: (np.array(v, float) if isinstance(v, list) and k != 'used_by_agis_al' else v) for k, v in r.items()}
        u = np.asarray(r['used_by_agis_al'], bool)
        for k in ('scan_pos_angle', 'parallax_factor_al'):
            v = np.atleast_1d(np.asarray(r[k], float)); r[k] = float(np.mean(v[u]) if (v.size == u.size and u.any()) else np.mean(v))
        r['agis_source_excess_noise'] = 0.0
        rows.append(r)
    d = G.transits_from_epoch_astrometry(rows)
    np.savez(f'data/passes_{name}.npz', **d)
    print(name, len(rows), 'rows ->', len(d['t']), 'passes; span', round(float(np.ptp(d['t']))), 'd; sig', d['sig'].min().round(3), d['sig'].max().round(3))
