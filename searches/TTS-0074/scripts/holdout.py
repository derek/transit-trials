"""Hold-out test for the three strongest TTS-0074 triples (29 Nov 2026). Written before it was run.

Fit from scratch (80 trial periods from 100 days to 1.5x the early span, period held fixed at each,
best then polished free) on the eclipses before the cut only: the time by which 70% of the
eclipses had been observed. Then predict the later eclipses' timing with that early orbit and
compare with what TESS saw, sector by sector (sector averages of deeper and shallower eclipses).
The same early data fitted with a fixed schedule (no third star) is the comparison.
Rule (set before running): pass if the orbit's prediction errors (rms) are under half the fixed
schedule's; fail if they are no better than it; otherwise caveat.
-> data/holdout.json
"""
import json, numpy as np
from multiprocessing import Pool
from scipy.optimize import least_squares
import fit_ltte as f
_bq = f.brentq
def _safe_brentq(*a, **k):
    try: return _bq(*a, **k)
    except ValueError: return float('nan')   # third star heavier than 100 Suns at this trial period: no minimum mass
f.brentq = _safe_brentq
HERE = __file__.rsplit('/scripts/', 1)[0]
M12 = {t: v['m12'] for t, v in json.load(open(f'{HERE}/data/final_fit.json')).items()}
_raw = f.series_raw
def cut_of(t):
    T, *_ = _raw(t); return float(np.quantile(T, 0.70))
def early(t):
    T, y, e, fl = _raw(t); c = cut_of(t); g = T < c; return T[g], y[g], e[g], fl[g]
def one(a):
    t, P = a; f.series_raw = lambda tic: early(tic)
    r = f.run_raw(t, m12=M12[str(t)], fixP=P); return t, P, r['chi2r_scaled_from'] * (r['n'] - 7), r
if __name__ == '__main__':
    jobs = []
    for t in map(int, M12):
        T, *_ = early(t); span = T.max() - T.min()
        jobs += [(t, float(P)) for P in np.exp(np.linspace(np.log(100), np.log(1.5 * span), 80))]
    with Pool(4) as p: res = p.map(one, jobs, chunksize=2)
    out = {}
    for t in map(int, M12):
        rr = [r for r in res if r[0] == t]; b = min(rr, key=lambda r: r[2])
        P0, r0 = b[1], b[3]
        T, y, e, fl = _raw(t); c = cut_of(t); g = T < c; T0 = T[g].mean()
        # polish the early fit with the period free, then predict
        def model(q, TT, FF):
            P2, tp, A, ee, w, c0, c1, ds = q
            return c0 + c1 * (TT - T0) + ds * (FF == 1) + f.ltte(TT, P2, tp, A, ee, w)
        q0 = [P0, r0['tp'], r0['A_min'], r0['e'], r0['w'], 0, 0, 0]
        s = least_squares(lambda q: (y[g] - model(q, T[g], fl[g])) / e[g], q0,
                          bounds=([P0 * 0.8, -1e6, 0, 0, -10, -1e3, -1, -1e3], [P0 * 1.25, 1e6, 1e3, 0.95, 10, 1e3, 1, 1e3]), max_nfev=4000)
        X = np.column_stack([np.ones(g.sum()), T[g] - T0, fl[g] == 1])
        cl, *_ = np.linalg.lstsq(X / e[g, None], y[g] / e[g], rcond=None)
        h = ~g
        res_orb = y[h] - model(s.x, T[h], fl[h])
        res_lin = y[h] - np.column_stack([np.ones(h.sum()), T[h] - T0, fl[h] == 1]) @ cl
        # sector averages (eclipses within 15 days of each other form one group)
        Th = T[h]; order = np.argsort(Th); grp = np.cumsum(np.r_[0, np.diff(Th[order]) > 15]); G = np.empty_like(grp); G[order] = grp
        so = np.array([res_orb[G == k].mean() for k in np.unique(G)]); sl = np.array([res_lin[G == k].mean() for k in np.unique(G)])
        rms_o, rms_l = float(np.sqrt(np.mean(so ** 2))), float(np.sqrt(np.mean(sl ** 2)))
        verdict = 'pass' if rms_o < 0.5 * rms_l else ('fail' if rms_o >= rms_l else 'caveat')
        out[str(t)] = dict(cut_btjd=c, n_early=int(g.sum()), n_late=int(h.sum()), late_groups=int(len(so)),
                           early_P2=float(s.x[0]), early_A=float(s.x[2]), early_e=float(s.x[3]), grid_best_P=P0,
                           rms_orbit_min=rms_o, rms_fixed_schedule_min=rms_l, ratio=rms_o / rms_l, outcome=verdict,
                           late_group_residuals_orbit=so.round(3).tolist(), late_group_residuals_fixed=sl.round(3).tolist())
        print(t, {k: v for k, v in out[str(t)].items() if not isinstance(v, list)})
    json.dump(out, open(f'{HERE}/data/holdout.json', 'w'), indent=1)
