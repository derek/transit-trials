"""TTS-0312 (Q-0124): do the 4 depth-trend leads of TTS-0274 follow the per-sector crowding correction? Measures only."""
import sys, json, warnings
sys.path.insert(0, 'tools'); sys.path.insert(0, 'searches/TTS-0274/scripts')
import numpy as np, pandas as pd
from scipy.optimize import least_squares
import hunt_kit as hk
import trend as tr
from transit import data
warnings.filterwarnings('ignore')
STARS = [230088370, 277447970, 196201652, 387259626]
smp = pd.read_csv('searches/TTS-0274/data/sample.csv').set_index('TIC ID')

def per_year(t, f, s, P, t0, T, d, sec_meta):
    fd = tr.detrend(t, f, s, t0, P, T); ok = np.isfinite(fd)
    t, fd, s = t[ok], fd[ok], s[ok]
    ph = (t - t0 + .5 * P) % P - .5 * P; near = np.abs(ph) < 2.5 * T
    t, fd, s = t[near], fd[near], s[near]
    sig = 1.4826 * np.median(np.abs(fd - np.median(fd)))
    g = lambda p: (fd - tr.trap(t, p[0], P + p[1], p[2], p[3], p[4])) / sig
    r = least_squares(g, [t0, 0, d, T, .15 * T], x_scale=[.003, 1e-5, .1 * d, .1 * T, .05 * T],
                      bounds=([t0 - .2, -2e-3, 0, .3 * T, 1e-3], [t0 + .2, 2e-3, 3 * d, 2.5 * T, .5 * T]))
    t0g, dP, dg, Tg, taug = r.x; Pg = P + dP; ratio = taug / Tg
    yr = tr.year_of(t); rows = []
    for y in np.unique(yr):
        m = yr == y
        ep = np.unique(np.round((t[m] - t0g) / Pg))
        cover = [e for e in ep if np.sum(np.abs(t[m] - (t0g + e * Pg)) < .5 * Tg) > .5 * Tg / (2 / 1440)]
        if len(cover) < 3: continue
        tm, fm = t[m], fd[m]
        gy = lambda p: (fm - tr.trap(tm, t0g + p[2], Pg, p[0], p[1], ratio * p[1])) / sig
        ry = least_squares(gy, [dg, Tg, 0], x_scale=[.1 * dg, .1 * Tg, .003], bounds=([0, .3 * Tg, -.1], [3 * dg, 2.5 * Tg, .1]))
        J = ry.jac; cov = np.linalg.pinv(J.T @ J) * max(1, np.sum(ry.fun ** 2) / max(1, len(fm) - 3)); e = np.sqrt(np.diag(cov))
        # sectors whose in-transit cadences are in this year, weighted by number of in-transit cadences
        intr = np.abs((tm - t0g + .5 * Pg) % Pg - .5 * Pg) < .5 * Tg
        secs, cnt = np.unique(s[m][intr], return_counts=True)
        crowd = np.average([sec_meta[int(k)]['CROWDSAP'] for k in secs], weights=cnt)
        flfr = np.average([sec_meta[int(k)]['FLFRCSAP'] for k in secs], weights=cnt)
        rel = sorted({sec_meta[int(k)]['DATA_REL'] for k in secs})
        rows.append(dict(year=int(y), t=float(np.mean(tm)), depth=float(ry.x[0]), err=float(e[0]), T=float(ry.x[1]), Terr=float(e[1]),
                         crowd=float(crowd), flfr=float(flfr), sectors=[int(k) for k in secs], data_rel=rel, n_tr=len(cover)))
    return rows

def slope(x, y, e):
    w = 1 / e ** 2; A = np.vstack([np.ones_like(x), x]).T
    cov = np.linalg.inv(A.T @ (A * w[:, None])); b = cov @ (A.T @ (w * y))
    chi2 = np.sum(w * (y - A @ b) ** 2); dof = len(x) - 2
    sc = max(1., np.sqrt(chi2 / dof)) if dof > 0 else 1.
    return b[1], np.sqrt(cov[1, 1]) * sc, b[0]

out = {}
for tic in STARS:
    r = smp.loc[tic]; P = r['Period (days)']; t0 = r['Epoch (BJD)'] - 2457000; T = r['Duration (hours)'] / 24; d = r['Depth (ppm)'] * 1e-6
    m = {}; L = data.load(tic, meta=m); t, f, s = tr.prep(L)
    rows = per_year(t, f, s, P, t0, T, d, m['per_sector'])
    x = (np.array([q['t'] for q in rows]) - np.mean([q['t'] for q in rows])) / 365.25
    dep = np.array([q['depth'] for q in rows]); er = np.array([q['err'] for q in rows]); C = np.array([q['crowd'] for q in rows])
    # depth the SAP flux would show without the crowding correction = PDCSAP depth x CROWDSAP
    b1, e1, m1 = slope(x, dep, er); b2, e2, m2 = slope(x, dep * C, er * C)
    out[str(tic)] = dict(toi=r['TOI'], tmag=r['TESS Mag'], rows=rows, depth_slope=[b1, e1, b1 / e1], depth_x_crowd_slope=[b2, e2, b2 / e2],
                         crowd_range=[float(C.min()), float(C.max())], crowd_slope_per_yr=float(np.polyfit(x, C, 1)[0]),
                         corr_depth_crowd=float(np.corrcoef(dep, C)[0, 1]) if len(rows) > 2 else None,
                         ppm_from_crowding=float(np.mean(dep) * (C.max() - C.min()) / np.mean(C)))
    print(tic, r['TOI'], 'years', len(rows), 'depth ppm', np.round(dep * 1e6), 'crowd', np.round(C, 4), 'slope sigma', round(b1 / e1, 1), '-> uncorrected', round(b2 / e2, 1), 'ratio dep/crowd range', round(out[str(tic)]['ppm_from_crowding'] * 1e6), flush=True)
json.dump(out, open('searches/TTS-0312/data/crowding.json', 'w'), indent=1, default=float)
