"""C-0010, TIC 165428213: where are the two eclipses and how long do they last, with errors?
Light curve: TESS-SPOC saved by TTS-0216 s01 (project folder hourly-searches/outputs/TTS-0216/lc_165428213.npz; pass its path as argv[1]).
Ephemeris and flattening as TTS-0216 s02/s03 (P 24.385158 d, t0 1920.7768, 2 d running median, eclipses masked).
Fits a trapezoid to each eclipse in the folded curve; errors by bootstrap over passes (re-drawing whole passes). Same code on the upside-down curve."""
import json, sys, numpy as np
from scipy.optimize import least_squares
P, T0 = 24.385158419872177, 1920.776820554116
d = np.load(sys.argv[1]); ok = np.isfinite(d['t']) & np.isfinite(d['f']) & (d['q'] == 0)
t, f, s = d['t'][ok], d['f'][ok] / np.nanmedian(d['f'][ok]), d['s'][ok]
ph = lambda p0: (((t - T0) / P - p0 + 0.5) % 1 - 0.5) * P * 24       # hours from phase p0
def flat(flux, mask):
    out = np.empty_like(flux)
    for sec in np.unique(s):
        m = s == sec; tt, ff, mm = t[m], flux[m], mask[m]
        tr = np.array([np.nanmedian(ff[(np.abs(tt - x) < 1.0) & ~mm]) if np.any((np.abs(tt - x) < 1.0) & ~mm) else np.nan for x in tt])
        out[m] = ff / tr
    return out
def trap(x, c, depth, ttot, tflat):                                   # hours
    tflat = min(tflat, ttot); a = np.abs(x - c)
    return np.where(a >= ttot / 2, 0, np.where(a <= tflat / 2, depth, depth * (ttot / 2 - a) / max((ttot - tflat) / 2, 1e-6)))
def fit(x, y, c0, tt0, d0, win):
    m = np.abs(x - c0) < win
    r = least_squares(lambda p: y[m] - 1 + trap(x[m], *p), [c0, d0, tt0, tt0 * 0.6], bounds=([c0 - 6, 0, 1, 0], [c0 + 6, 0.5, 30, 30]))
    return r.x
out = {}
cycle = np.floor((t - T0) / P + 0.3).astype(int)                      # one id per orbit
for label, flux in [('real', f), ('upside_down', 2 - f)]:
    res = {}
    for name, p_init, tt0, d0, win in [('primary', 0.0, 13.0, 0.10, 16), ('secondary', 0.3177, 5.0, 0.008, 8)]:
        mask = (np.abs(ph(0.0)) < 10) | (np.abs(ph(0.3177)) < 5)
        fl = flat(flux, mask)
        x = ph(p_init)
        if label == 'upside_down': d0 = d0 / 4
        best = fit(x, fl, 0.0, tt0, d0, win)
        rng = np.random.default_rng(1); boots = []
        cyc = np.unique(cycle[np.abs(x) < win])
        for _ in range(300):
            pick = rng.choice(cyc, len(cyc)); sel = np.concatenate([np.where((cycle == c) & (np.abs(x) < win))[0] for c in pick])
            try: boots.append(fit(x[sel], fl[sel], best[0], best[2], best[1], win))
            except Exception: pass
        b = np.array(boots)
        res[name] = dict(centre_h=float(best[0]), depth=float(best[1]), total_h=float(best[2]), flat_h=float(best[3]),
                         centre_err_h=float(b[:, 0].std()), depth_err=float(b[:, 1].std()), total_err_h=float(b[:, 2].std()), n_boot=len(b), n_orbits=len(cyc))
        print(label, name, res[name])
    out[label] = res
json.dump(out, open('data/eclipse_timing_165428213.json', 'w'), indent=1)
