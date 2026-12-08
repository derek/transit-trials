"""TTS-0257 s02: per-visit radial velocities of both stars. Which periods do they show, and does a shuffled-time control beat them?
Usage: python3 s02_rv.py OUT.json. Reads data/RvsEpochParametersSingle_<id>.parquet (Gaia DR4 bulk)."""
import sys, json, numpy as np, pyarrow.parquet as pq
from astropy.timeseries import LombScargle
A, B = '1114978698362637312', '1114978702659123328'
def load(sid):
    d = pq.read_table(f'data/RvsEpochParametersSingle_{sid}.parquet').to_pylist()
    ok = [r for r in d if r['rv_validity_flag'] and r['outlier_status'] == 0 and r['radial_velocity'] is not None and r['radial_velocity_error']]
    return (np.array([r['obs_time_rv'] for r in ok]), np.array([r['radial_velocity'] for r in ok]), np.array([r['radial_velocity_error'] for r in ok]), len(d))
def peak(t, v, e, fmin, fmax, n=40000, seed=None):
    f = np.linspace(fmin, fmax, n); 
    if seed is not None:
        v = np.random.default_rng(seed).permutation(v)  # shuffle values among times (errors kept with times)
    p = LombScargle(t, v, e).power(f)
    return f, p
def sine_fit(t, v, e, P):
    w = 1 / e; X = np.vstack([np.ones_like(t), np.sin(2*np.pi*t/P), np.cos(2*np.pi*t/P)]).T
    b, *_ = np.linalg.lstsq(X * w[:, None], v * w, rcond=None); r = (v - X @ b) * w
    return float(r @ r), float(np.hypot(b[1], b[2])), float(b[0])
out = {}
for name, sid in (('A', A), ('B', B)):
    t, v, e, nraw = load(sid); res = dict(n_rows=nraw, n_used=len(t), span_d=float(np.ptp(t)), rv_mean=float(np.mean(v)), rv_std=float(np.std(v)), median_err=float(np.median(e)))
    f, p = peak(t, v, e, 1/200., 1/3.)
    top = []
    for i in np.argsort(-p):
        if all(abs(f[i]-f[j]) > 1/ (np.ptp(t)) for j in top): top.append(i)
        if len(top) >= 5: break
    res['top_peaks'] = [dict(period=float(1/f[i]), power=float(p[i])) for i in top]
    shuf = [float(peak(t, v, e, 1/200., 1/3., n=8000, seed=s)[1].max()) for s in range(300)]
    res['shuffle_max_power_p95'] = float(np.percentile(shuf, 95)); res['shuffle_max_power_max'] = float(max(shuf))
    chi0 = float(np.sum(((v - np.average(v, weights=1/e**2))/e)**2)); res['chi2_const'] = chi0
    res['sine_at'] = {str(P): dict(zip(('chi2', 'amp_kms', 'gamma'), sine_fit(t, v, e, P))) for P in (15.7047, 16.5205, 15.705*2, 16.52*2)}
    out[name] = res; print(name, json.dumps(res, indent=1))
    np.save(f'data/rv_{name}.npy', np.vstack([t, v, e]))
json.dump(out, open(sys.argv[1], 'w'), indent=1)
