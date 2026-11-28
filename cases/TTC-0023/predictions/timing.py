"""Goliath (TIC 93622019): numbers for its dated prediction (case.yaml `predictions`).

    python3 cases/TTC-0023/predictions/timing.py > cases/TTC-0023/predictions/timing.json

Times every QLP transit (shared cache, lccache) with a fixed trapezoid of the deep-test fit's length and shape, fits a
straight-line schedule, and projects its uncertainty to TESS Sectors 111-114 (up to about BTJD 4500, spring 2027).
Errors are scaled up by sqrt(reduced chi2) when the timings scatter more than their error bars. Also measures the dip
depth per sector with the same trapezoid (a simpler shape than the deep fit, so its depths run lower than 1.08%)."""
import json, os, sys
import numpy as np
sys.path.insert(0, os.environ.get('LCCACHE_SHARED', '/mnt/project-files/shared-data'))
import lccache as lc
g = lc.lightcurve(93622019, 'qlp').good(); t, f, s = (np.asarray(g[k]) for k in ('time', 'det_flux', 'sector'))
ok = np.isfinite(t) & np.isfinite(f); t, f, s = t[ok], f[ok], s[ok]
P0, T00, T14, flat, dep = 2.1238901237958707, 1573.7027274554603, 2.932359521159953/24, 0.7351809706532437, 0.010762
def trap(dt, depth=dep):
    a = np.abs(dt); T23 = flat*T14; m = np.zeros_like(dt)
    m[a <= T23/2] = depth
    ing = (a > T23/2) & (a < T14/2); m[ing] = depth*(T14/2-a[ing])/((T14-T23)/2)
    return 1 - m
rows = []
for n in range(int((t.min()-T00)/P0)-1, int((t.max()-T00)/P0)+2):
    tc = T00+n*P0; w = np.abs(t-tc) < 0.3
    if w.sum() < 20: continue
    tt, ff = t[w], f[w]
    oot = np.abs(tt-tc) > T14/2+0.02
    intr = np.abs(tt-tc) < T14/2
    if oot.sum() < 10 or intr.sum() < 0.6*(T14/np.median(np.diff(tt))): continue   # need most of the dip covered
    ff = ff/np.median(ff[oot]); sig = 1.4826*np.median(np.abs(ff[oot]-1))
    grid = np.arange(-0.04, 0.04, 0.0002)
    def chi(x, d=dep): return np.sum(((ff-trap(tt-tc-x, d))/sig)**2)
    c = np.array([chi(x) for x in grid]); j = np.argmin(c)
    if j in (0, len(grid)-1): continue
    lo = grid[c-c[j] <= 1.0]; err = (lo.max()-lo.min())/2
    # depth at best time: linear least squares on depth
    shape = 1-trap(tt-tc-grid[j], 1.0)
    dd = np.sum(shape*(1-ff))/np.sum(shape**2); de = sig/np.sqrt(np.sum(shape**2))
    rows.append((n, tc+grid[j], max(err, 0.0002), dd, de, int(np.median(s[w]))))
R = np.array(rows); n, T, e = R[:, 0], R[:, 1], R[:, 2]
A = np.vstack([np.ones_like(n), n]).T; W = 1/e**2
cov = np.linalg.inv(A.T @ (A*W[:, None])); beta = cov @ (A.T @ (W*T))
res = T-A@beta; chi2r = np.sum(res**2*W)/(len(T)-2); scale = max(1.0, np.sqrt(chi2r)); cov *= scale**2
nmid = n.mean()
def proj(btjd):
    k = round((btjd-beta[0])/beta[1]); v = np.array([1, k]); return k, beta[0]+k*beta[1], np.sqrt(v@cov@v)*1440
out = {'made_by': 'cases/TTC-0023/predictions/timing.py', 'source': 'QLP det_flux via lccache, quality == 0', 'n_transits': len(T), 'sectors': sorted(set(int(x) for x in R[:, 5])), 'period_d': beta[1], 'period_err_d': np.sqrt(cov[1, 1]),
       't0_btjd': beta[0], 'reduced_chi2': chi2r, 'error_scale': scale, 'per_transit_err_min_median': float(np.median(e)*1440),
       'residual_rms_min': float(np.std(res)*1440),
       'projection': {str(b): dict(zip(('epoch', 'mid_btjd', 'err_min'), proj(b))) for b in (4380, 4500)},
       'depth_weighted_mean': float(np.sum(R[:, 3]/R[:, 4]**2)/np.sum(1/R[:, 4]**2)), 'depth_err': float(1/np.sqrt(np.sum(1/R[:, 4]**2))),
       'depth_per_sector': {str(sec): [float(np.sum((R[R[:, 5] == sec, 3])/R[R[:, 5] == sec, 4]**2)/np.sum(1/R[R[:, 5] == sec, 4]**2)),
                                       float(1/np.sqrt(np.sum(1/R[R[:, 5] == sec, 4]**2)))] for sec in sorted(set(R[:, 5]))}}
print(json.dumps(out, indent=1, default=float))
