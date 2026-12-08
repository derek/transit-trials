"""Do the pulsations get weaker or stronger during the eclipse? Fixed frequencies and phases are fitted on out-of-eclipse
data of the same sector; inside an eclipse window the eclipse is fitted as a smooth polynomial and one number `a`
(pulse amplitude relative to out of eclipse; 1 = unchanged) is fitted. Control: the same on 300 random out-of-eclipse windows."""
import json, numpy as np
from astropy.timeseries import LombScargle
P, T0, PH2 = 14.655334112974495, 1468.8375113492573, 0.461
HALF = 3.5 / 24; DEG = 5
d = np.load('data/lc_53417999.npz')
ok = np.isfinite(d['t']) & np.isfinite(d['f']) & (d['q'] == 0)
t, f, s = d['t'][ok], d['f'][ok], d['s'][ok]; f = f / np.nanmedian(f)
ph = ((t - T0) / P + 0.5) % 1 - 0.5; pp = ((t - T0) / P) % 1
eclmask = (np.abs(ph * P) < 0.5) | (np.abs(pp - PH2) * P < 0.4)
rng = np.random.default_rng(1)
out = {}
def design(tt, freqs, tref):
    cols = []
    for fr in freqs:
        cols += [np.sin(2 * np.pi * fr * (tt - tref)), np.cos(2 * np.pi * fr * (tt - tref))]
    return np.array(cols).T
for sec in np.unique(s):
    m = s == sec; tt, ff, ee = t[m], f[m], eclmask[m]
    # slow trend: running median of out-of-eclipse points (1 d), interpolated
    o = ~ee
    trend = np.array([np.nanmedian(ff[o][np.abs(tt[o] - a) < 0.5]) if np.any(np.abs(tt[o] - a) < 0.5) else np.nan for a in tt])
    ok2 = np.isfinite(trend); tt, ff, ee, trend = tt[ok2], ff[ok2], ee[ok2], trend[ok2]
    r = ff - trend; o = ~ee
    tref = tt.mean(); nyq = 0.5 / np.median(np.diff(tt))
    # frequencies: iterative prewhitening on out-of-eclipse residuals
    freqs = []; rr = r[o].copy()
    grid = np.linspace(0.8, nyq * 0.97, 8000)
    for _ in range(5):
        pw = LombScargle(tt[o], rr).power(grid, normalization='psd'); i = int(np.argmax(pw)); freqs.append(float(grid[i]))
        X = design(tt[o], freqs, tref); c, *_ = np.linalg.lstsq(X, r[o], rcond=None); rr = r[o] - X @ c
    X = design(tt[o], freqs, tref); c, *_ = np.linalg.lstsq(X, r[o], rcond=None)
    amps = [float(np.hypot(c[2 * k], c[2 * k + 1])) for k in range(len(freqs))]
    resid_sd = float(np.std(r[o] - X @ c))
    sec_out = {'freqs_cpd': freqs, 'amps_ppt': [1e3 * a for a in amps], 'resid_sd_ppt': 1e3 * resid_sd, 'n_out': int(o.sum())}
    def fit_a(tc):
        w = np.abs(tt - tc) < HALF
        if w.sum() < 12: return None
        pul = design(tt[w], freqs, tref) @ c            # pulsation model from out-of-eclipse fit
        x = (tt[w] - tc) / HALF
        V = np.vander(x, DEG + 1)
        A = np.column_stack([pul, V])
        coef, res_, rk, sv = np.linalg.lstsq(A, r[w], rcond=None)
        cov = np.linalg.inv(A.T @ A) * np.var(r[w] - A @ coef, ddof=A.shape[1])
        return float(coef[0]), float(np.sqrt(cov[0, 0])), int(w.sum())
    # eclipse windows
    ev = {}
    for kind, centres in [('primary', [T0 + k * P for k in range(-5, 60)]), ('secondary', [T0 + (k + PH2) * P for k in range(-5, 60)])]:
        ev[kind] = []
        for tc in centres:
            if tt.min() - 0.05 < tc < tt.max() + 0.05:
                r_ = fit_a(tc)
                if r_: ev[kind].append({'tc': float(tc), 'a': r_[0], 'err': r_[1], 'n': r_[2]})
    # control: random windows away from any eclipse, sampled where the data are
    ctrl = []
    free = tt[o]
    for _ in range(300):
        tc = rng.choice(free)
        if np.any(ee[np.abs(tt - tc) < HALF * 1.5]) : continue
        r_ = fit_a(tc)
        if r_: ctrl.append(r_[0])
    sec_out.update(events=ev, control_a_mean=float(np.mean(ctrl)), control_a_sd=float(np.std(ctrl)), control_n=len(ctrl),
                   control_a_p2_5=float(np.percentile(ctrl, 2.5)), control_a_p97_5=float(np.percentile(ctrl, 97.5)))
    out[f's{sec}'] = sec_out
json.dump(out, open('data/pulse_in_eclipse.json', 'w'), indent=1)
for k, v in out.items():
    print(k, {x: (round(y, 3) if isinstance(y, float) else y) for x, y in v.items() if x != 'events'})
    for kind, L in v['events'].items():
        for e in L: print('  ', kind, round(e['tc'], 2), 'a=%.2f +- %.2f n=%d' % (e['a'], e['err'], e['n']))
