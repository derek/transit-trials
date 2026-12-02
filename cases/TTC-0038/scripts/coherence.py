"""Is the 1.66-day brightness wave locked to the dips? Fit 1x and 2x sine waves at exactly twice the dip period
in each sector (2-min light curve, no detrending beyond a per-segment quadratic, dips masked) and compare the
phase of the wave between 2020 (sectors 24, 25) and 2022 (sector 51). Also the 0.83-d dips split by which half
of the 1.66-d cycle they fall in (= odd/even). Usage: python coherence.py PHASE_JSON OUTDIR"""
import json, sys, os
import numpy as np
from transit import data
R0 = json.load(open(sys.argv[1])); out = sys.argv[2]; os.makedirs(out, exist_ok=True)
P, t0, D = R0['near_toi']['P'], R0['near_toi']['t0'], R0['near_toi']['dur_h'] / 24
L = data.load(310231275, source='spoc2min')
t, f, s = np.asarray(L['t']), np.asarray(L['f'], float), np.asarray(L['s'])
ok = np.isfinite(t) & np.isfinite(f); t, f, s = t[ok], f[ok], s[ok]
fd = f.copy()
for ss in np.unique(s):
    m = np.where(s == ss)[0]
    for g in np.split(m, np.where(np.diff(t[m]) > 0.5)[0] + 1):
        if len(g) < 50: continue
        x = t[g] - t[g].mean(); fd[g] = f[g] / np.polyval(np.polyfit(x, f[g], 2), x)
dip = np.abs(((t - t0) / P + 0.5) % 1 - 0.5) * P < D
use = ~dip & (np.abs(fd - np.median(fd)) < 5 * np.std(fd))
res = dict(P_dip=P, t0=t0, P_wave=2 * P, sectors={})
for lab, m in (('24', s == 24), ('25', s == 25), ('51', s == 51), ('24+25', (s == 24) | (s == 25))):
    m = m & use; x = 2 * np.pi * (t[m] - t0) / (2 * P)
    A = np.vstack([np.ones_like(x), np.cos(x), np.sin(x), np.cos(2 * x), np.sin(2 * x)]).T
    c, *_ = np.linalg.lstsq(A, fd[m], rcond=None)
    # bootstrap by 1-day blocks for honest errors
    day = np.floor(t[m]).astype(int); days = np.unique(day); rng = np.random.default_rng(1); bs = []
    for _ in range(200):
        pick = rng.choice(days, len(days)); idx = np.concatenate([np.where(day == d)[0] for d in pick])
        cb, *_ = np.linalg.lstsq(A[idx], fd[m][idx], rcond=None); bs.append(cb)
    bs = np.array(bs)
    ph1 = lambda cc: (np.arctan2(cc[2], cc[1]) / (2 * np.pi)) % 1
    ph2 = lambda cc: (np.arctan2(cc[4], cc[3]) / (4 * np.pi)) % 0.5
    p1 = ph1(c); p1b = np.array([ph1(b) for b in bs]); d1 = ((p1b - p1 + 0.5) % 1) - 0.5
    p2 = ph2(c); p2b = np.array([ph2(b) for b in bs]); d2 = ((p2b - p2 + 0.25) % 0.5) - 0.25
    res['sectors'][lab] = dict(amp_1x_ppm=float(np.hypot(c[1], c[2]) * 1e6), amp_1x_err=float(np.std(np.hypot(bs[:, 1], bs[:, 2])) * 1e6),
                               phase_max_1x=float(p1), phase_err_1x=float(np.std(d1)),
                               amp_2x_ppm=float(np.hypot(c[3], c[4]) * 1e6), amp_2x_err=float(np.std(np.hypot(bs[:, 3], bs[:, 4])) * 1e6),
                               phase_max_2x=float(p2), phase_err_2x=float(np.std(d2)))
# subtract each sector's fitted wave (1x + 2x at twice the dip period; plus 3x and 4x) before measuring the dips
fw = fd.copy()
for ss in np.unique(s):
    m = (s == ss); x = 2 * np.pi * (t[m] - t0) / (2 * P)
    A = np.vstack([np.ones_like(x)] + [fn(k * x) for k in (1, 2, 3, 4) for fn in (np.cos, np.sin)]).T
    c, *_ = np.linalg.lstsq(A[use[m]], fd[m][use[m]], rcond=None); fw[m] = fd[m] / (A @ c)
fd = fw
res['wave_removed_before_dips'] = 'sine waves at 1, 2, 3 and 4 times per 1.66-d cycle, fitted per sector with the dips masked'
# dips by half of the 1.66-day cycle, with the period's own uncertainty ignored (the fit's)
ep = np.round((t - t0) / P).astype(int); intr = dip & (np.abs(((t - t0) / P + 0.5) % 1 - 0.5) * P < D / 2)
for lab, m in (('dips_even', intr & (ep % 2 == 0)), ('dips_odd', intr & (ep % 2 == 1))):
    res[lab] = dict(depth_ppm=float((1 - fd[m].mean()) * 1e6), err_ppm=float(np.std(fd[use]) / np.sqrt(m.sum()) * 1e6), n=int(m.sum()))
json.dump(res, open(os.path.join(out, 'coherence.json'), 'w'), indent=1)
print(json.dumps(res, indent=1))
