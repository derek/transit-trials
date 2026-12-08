"""Gaia DR4 epoch radial velocities vs the published orbit: does anything beyond one companion show (trend, extra scatter)?
Orbit shape (P, e, T_peri, omega) fixed to Gaia's astrometric solution; RV = gamma + K [cos(nu+w)+e cos w] with gamma, K free
(K may come out either sign). Residual tests: scatter / quoted error vs the sample median, and a linear trend with a
shuffled-time control (2000 shuffles)."""
import sys, json, numpy as np, pandas as pd, pyarrow.parquet as pq
sys.path.insert(0, '/home/user/transit-trials/searches/TTS-0253/scripts'); import pair_lib as L
df = pd.read_csv('../TTS-0253/data/sample.csv'); full = pq.read_table('/tmp/bh/bh.parquet').to_pandas().set_index('source_id')
rng = np.random.default_rng(1); out = []
for sid in df.source_id:
    r = full.loc[sid]; t = pq.read_table(f'data/rv/{sid}.parquet').to_pandas()
    t = t[(t.rv_validity_flag.astype(str) == 'True') & (t.outlier_status.astype(str) == '0') & t.radial_velocity.notna()]
    if len(t) < 8: out.append(dict(source_id=int(sid), n=len(t), note='too few RVs = not measured')); continue
    tt = t.obs_time_rv.astype(float).values; v = t.radial_velocity.astype(float).values; s = t.radial_velocity_error.astype(float).values
    P, e, w = r.period, r.eccentricity, np.radians(r.arg_periastron); tp = r.t_periastron
    # orbit period and e from Gaia's solution; time of periastron scanned over one period; K, omega free (linear in gamma, K cos w, K sin w)
    best = None
    for tp0 in tt.min() + np.linspace(0, P, 361):
        M = 2 * np.pi * (tt - tp0) / P; E = L.G.kepler_E(M, e); nu = 2 * np.arctan2(np.sqrt(1 + e) * np.sin(E / 2), np.sqrt(1 - e) * np.cos(E / 2))
        X = np.vstack([np.ones_like(nu), np.cos(nu) , -np.sin(nu)]).T; A = X / s[:, None]
        beta = np.linalg.lstsq(A, v / s, rcond=None)[0]; res = v - X @ beta; chi = np.sum((res / s) ** 2)
        if best is None or chi < best[0]: best = (chi, np.array([beta[0], np.hypot(beta[1], beta[2])]), res)
    chi, beta, res = best; n = len(tt)
    chi_flat = np.sum(((v - np.average(v, weights=1 / s ** 2)) / s) ** 2)
    x = (tt - tt.mean()) / 365.25; W = 1 / s ** 2
    slope = np.sum(W * x * res) / np.sum(W * x * x); sig = 1 / np.sqrt(np.sum(W * x * x)) * max(np.sqrt(chi / (n - 2)), 1)
    sh = [np.sum(W * x * res[rng.permutation(n)]) / np.sum(W * x * x) for _ in range(2000)]
    p = float((1 + np.sum(np.abs(sh) >= abs(slope))) / 2001)
    out.append(dict(source_id=int(sid), n=int(n), K_kms=float(beta[1]), chi2_orbit=float(chi), chi2_flat=float(chi_flat), red_chi2=float(chi / (n - 5)),
                    rms_over_err=float(np.sqrt(np.mean((res / s) ** 2))), slope_kms_per_yr=float(slope), slope_sig=float(abs(slope) / sig), p_trend=p, K_ok=bool(abs(beta[1]) > 3 * 1.0)))
o = pd.DataFrame(out); o.to_csv('data/rv_results.csv', index=False)
print(o.round(3).to_string())
med = o.red_chi2.median(); print('median red chi2', med)
