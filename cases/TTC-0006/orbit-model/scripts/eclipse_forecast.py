"""Forecast eclipse mid-times and depths for TIC 300560295 (Carousel), 2026-2031, from the three-star model.
Uses the repository's photodyn.py (states/propagate) unchanged. Mid-time = minimum sky separation of the pair
with the light-travel correction, as in photodyn.Model.geometry. Checked against timing_model_curve.csv."""
import sys, os, json, csv
OM = sys.argv[1]                       # cases/TTC-0006/orbit-model
OUT = sys.argv[2]
sys.path.insert(0, os.path.join(OM, 'scripts'))
import numpy as np, photodyn as PD
from ecl import blocked_fraction as bf
U = (0.47, 0.19)
KREF = 1325.6175   # cycle numbering of timing_model_curve.csv / primary_eclipse_times.csv: k=-27 at BTJD 1325.62

def events(p, ks, kind):
    d = dict(zip(PD.NAMES, p))
    best_lin = KREF + d['P1'] * (ks + 27) + (8.35 if kind == 'sec' else 0.0)
    cen = np.sort(best_lin)
    R, V, Z, VZ, d = PD.states(p, cen)
    mu = PD.G * (d['m1'] + d['m2'])
    l1 = (1 - d['l3']) / (1 + d['fr']); l2 = l1 * d['fr']
    out = []
    for j in range(len(cen)):
        dt0 = np.linspace(-0.6, 0.6, 4801)
        dt = dt0 + (Z[j] + VZ[j] * dt0) / PD.C
        X = PD.propagate(np.repeat(R[j:j+1], len(dt), 0), np.repeat(V[j:j+1], len(dt), 0), mu, dt)
        sep = np.hypot(X[:, 0], X[:, 1]) / PD.RSUN
        front = X[:, 2] > 0 if kind == 'pri' else X[:, 2] < 0
        s = np.where(front, sep, np.inf); i = int(np.argmin(s))
        if kind == 'pri': dep = l1 * bf(np.array([sep[i]]), d['R2'], d['R1'], *U)[0]
        else: dep = l2 * bf(np.array([sep[i]]), d['R1'], d['R2'], *U)[0]
        out.append((cen[j] + dt0[i], dep))
    return np.array(out)

best = json.load(open(os.path.join(OM, 'data', 'best_fit.json')))
pb = [best[n] for n in PD.NAMES]
# check against the stored best-fit timing curve
ref = list(csv.DictReader(open(os.path.join(OM, 'data', 'timing_model_curve.csv'))))
kchk = np.array([int(r['k']) for r in ref[::20]])
e = events(pb, kchk, 'pri'); ref_t = np.array([float(r['primary_model_btjd']) for r in ref[::20]])
es = events(pb, kchk, 'sec'); ref_s = np.array([float(r['secondary_model_btjd']) for r in ref[::20]])
chk = {'primary_max_diff_min': float(np.abs(e[:, 0] - ref_t).max() * 1440), 'secondary_max_diff_min': float(np.abs(es[:, 0] - ref_s).max() * 1440)}
print('check vs timing_model_curve.csv', chk)
# future cycles: BTJD 4252.5 to 5917.5 (about 30 Jul 2026 to 22 Feb 2031)
T0, T1 = 4252.5, 5917.5
k0 = int(np.ceil((T0 - KREF) / best['P1'])) - 27; k1 = int(np.floor((T1 - KREF) / best['P1'])) - 27
ks = np.arange(k0, k1 + 1)
rows = list(csv.DictReader(open(os.path.join(OM, 'data', 'posterior_samples_thinned.csv'))))
rng = np.random.default_rng(20261128); pick = rng.choice(len(rows), int(sys.argv[3]) if len(sys.argv) > 3 else 200, replace=False)
P = [[float(rows[i][n]) for n in PD.NAMES] for i in pick]
Tp = []; Dp = []; Ts = []; Ds = []
for q in P:
    a = events(q, ks, 'pri'); b = events(q, ks, 'sec')
    Tp.append(a[:, 0]); Dp.append(a[:, 1]); Ts.append(b[:, 0]); Ds.append(b[:, 1])
Tp, Dp, Ts, Ds = map(np.array, (Tp, Dp, Ts, Ds))
bp = events(pb, ks, 'pri'); bs = events(pb, ks, 'sec')
pc = lambda x: np.percentile(x, [2.5, 50, 97.5], axis=0)
with open(os.path.join(OUT, 'eclipse_forecast_2026-2031.csv'), 'w', newline='') as f:
    w = csv.writer(f)
    w.writerow(['cycle', 'kind', 'mid_btjd_median', 'mid_bjd_tdb_median', 'mid_utc_approx', 'mid_95_lo_btjd', 'mid_95_hi_btjd',
                'spread_95_minutes', 'depth_pct_median', 'depth_pct_95_lo', 'depth_pct_95_hi', 'best_fit_mid_btjd'])
    import datetime as _dt
    def utc_of(btjd):   # TDB - UTC = 69.184 s (37 leap seconds + 32.184 s), fine to a few ms
        return (_dt.datetime(1858,11,17)+_dt.timedelta(days=btjd+2457000.0-2400000.5, seconds=-69.184)).strftime('%Y-%m-%d %H:%M')
    for kind, T, D, B in (('deep', Tp, Dp, bp), ('shallow', Ts, Ds, bs)):
        qt = pc(T); qd = pc(D) * 100
        for j, k in enumerate(ks):
            utc = utc_of(qt[1, j])
            w.writerow([k, kind, f'{qt[1,j]:.5f}', f'{qt[1,j]+2457000:.5f}', utc, f'{qt[0,j]:.5f}', f'{qt[2,j]:.5f}',
                        f'{(qt[2,j]-qt[0,j])*1440:.1f}', f'{qd[1,j]:.3f}', f'{qd[0,j]:.3f}', f'{qd[2,j]:.3f}', f'{B[j,0]:.5f}'])
json.dump({'what': 'forecast eclipse times and depths, BTJD 4252.5 to 5917.5 (Aug 2026 to Feb 2031)', 'samples': len(P), 'seed': 20261128,
           'cycles': [int(k0), int(k1)], 'check_against_timing_model_curve': chk, 'limb_darkening': U,
           'note': 'mid-time = least sky separation of the pair, light-travel corrected (photodyn.Model.geometry); depth = light blocked at that moment'},
          open(os.path.join(OUT, 'eclipse_forecast_notes.json'), 'w'), indent=1)
print('cycles', k0, k1, 'deep 2030-01 depth etc written')
