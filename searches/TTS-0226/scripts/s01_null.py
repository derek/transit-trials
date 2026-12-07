"""Upside-down Gaia check (rule: data/RULE_WRITTEN_FIRST.md). Uses gaiats.search / box_depth unchanged."""
import sys, json, time, numpy as np, pandas as pd, pyarrow.parquet as pq
sys.path.insert(0, '/home/user/transit-trials/ops/gaia_dr4_s1/lib'); import gaiats as G
from multiprocessing import Pool
B = '/home/user/transit-trials/searches/TTS-0225/data/'
R = pd.read_csv(B + 'dip_counts.csv'); V = pd.read_csv(B + 'vpt.csv').set_index('source_id')
E = pq.read_table(B + 'epochs.parquet').to_pandas(); E = E[np.isfinite(E.g_flux) & (E.g_flux > 0)]
GC = 6.674e-8
def rho_from(P, dur):
    aR = P / (np.pi * dur); return float(np.clip(3 * np.pi * aR**3 / (GC * (P * 86400)**2), 0.05, 50))
def prep(t, f, win=30.0):
    o = np.argsort(t); t, f = t[o], f[o]; y = f / np.median(f) - 1
    y = y - np.array([np.median(y[np.abs(t - ti) < win]) for ti in t])
    s = np.full_like(y, 1.4826 * np.median(np.abs(y - np.median(y)))); return t, y, s
def one(sid):
    e = E[E.source_id == sid]; v = V.loc[sid]; t, y, s = prep(e.g_obs_time.values, e.g_flux.values)
    rho = rho_from(v.transit_period, v.transit_duration)
    d, de, n = G.box_depth(t, y, s, v.transit_period, v.transit_reference_time, v.transit_duration)
    real_snr = float(d / de) if n else float('nan')
    nb = G.search(t, -y, s, rho, pmin=0.4, pmax=60.0)
    rb = G.search(t, y, s, rho, pmin=0.4, pmax=60.0)
    return dict(source_id=int(sid), rho=rho, real_snr_gaia_eph=real_snr, n_in=n, null_best_snr=float(nb['snr']), null_best_P=float(nb['P']),
                real_best_snr=float(rb['snr']), real_best_P=float(rb['P']))
if __name__ == '__main__':
    ids = R.source_id.tolist()[:int(sys.argv[1])] if len(sys.argv) > 1 else R.source_id.tolist()
    t0 = time.time()
    with Pool(4) as p: out = p.map(one, ids)
    O = pd.DataFrame(out).merge(R[['source_id', 'gaia', 'tic', 'n_dips', 'tess_dips', 'gaia_period', 'G']], on='source_id')
    O.to_csv('data/null_check.csv' if len(sys.argv) == 1 else '/tmp/null_try.csv', index=False); print(O.head().to_string()); print(round(time.time() - t0), 's')
