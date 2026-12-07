"""TESS ephemeris for TIC 99146025: per-dip mid-times from a trapezoid template, then a straight-line fit (cycle vs time) for
P and T0 with errors scaled by the scatter. Light curve via tools/hunt_kit.py (TESS-SPOC else QLP), DIPLO's periodic.prep."""
import sys, json, numpy as np
sys.path.insert(0, '/home/user/transit-trials/tools'); import hunt_kit as hk
from transit import periodic, data
from scipy.optimize import least_squares
TIC = 99146025; P0, T00 = 3.015330145737655, 1492.8536668236084   # TTS-0192 data/deep_99146025.json
L, src = hk.load(TIC); st = data.star(TIC, gaia=False)
t, f, sd, info = periodic.prep(L, invert=False, star=st); sd = float(np.atleast_1d(sd).mean()) if np.size(sd) == 1 else np.asarray(sd)
print('source', src, 'points', len(t), 'span', t.min(), t.max())
def trap(tt, tc, dep, T14, T12):
    x = np.abs(tt - tc); y = np.zeros_like(tt)
    full = x <= T14/2 - T12; y[full] = dep
    ing = (x > T14/2 - T12) & (x < T14/2); y[ing] = dep * (T14/2 - x[ing]) / T12
    return 1 - y
# global shape on the fold
ph = ((t - T00)/P0 + 0.5) % 1 - 0.5; dt = ph*P0; w = np.abs(dt) < 0.4
r = least_squares(lambda p: (f[w] - trap(dt[w], p[0], p[1], p[2], p[3]))/sd, [0, 0.021, 0.13, 0.02],
                  bounds=([-0.05, 0, 0.03, 0.002], [0.05, 0.1, 0.4, 0.1]))
tc0, dep, T14, T12 = r.x; print('fold shape: depth %.5f T14 %.4f d (%.2f h) T12 %.4f' % (dep, T14, T14*24, T12))
cyc = np.round((t - T00)/P0).astype(int); rows = []
for c in np.unique(cyc):
    tc = T00 + c*P0; m = np.abs(t - tc) < 0.35
    if (np.abs(t[m] - tc) < T14/2).sum() < 3 or (np.abs(t[m]-tc) > T14/2).sum() < 6: continue
    best = None
    for g in np.linspace(-0.03, 0.03, 13):
        q = least_squares(lambda p: (f[m] - p[1]*trap(t[m], p[0], dep, T14, T12))/sd, [tc+g, 1.0])
        if best is None or q.cost < best.cost: best = q
    J = best.jac; cov = np.linalg.pinv(J.T @ J) * max(1, 2*best.cost/(m.sum()-2))
    rows.append(dict(cycle=int(c), tmid=float(best.x[0]), err=float(np.sqrt(cov[0, 0])), n=int(m.sum())))
R = np.array([[r['cycle'], r['tmid'], r['err']] for r in rows])
A = np.vstack([np.ones(len(R)), R[:, 0]]).T; W = 1/R[:, 2]**2
cov = np.linalg.inv(A.T @ (A*W[:, None])); b = cov @ (A.T @ (W*R[:, 1]))
res = R[:, 1] - A @ b; chi2r = float(np.sum(res**2*W)/(len(R)-2)); cov *= max(1, chi2r)
out = dict(source=src, n_points=int(len(t)), fold_depth=float(dep), T14_d=float(T14), T12_d=float(T12),
           n_dips_timed=len(rows), T0_btjd=float(b[0]), T0_err=float(np.sqrt(cov[0, 0])), P=float(b[1]), P_err=float(np.sqrt(cov[1, 1])),
           cov=cov.tolist(), chi2_red=chi2r, rms_resid_min=float(np.std(res)*1440), dips=rows)
json.dump(out, open('data/tess_ephemeris.json', 'w'), indent=1)
print(json.dumps({k: v for k, v in out.items() if k not in ('dips', 'cov')}, indent=1))
