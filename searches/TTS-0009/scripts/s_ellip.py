# Ellipsoidal (egg-shape) test, generalised from toi-revet/TIC279475441/scripts/ellip.py: undetrended flux,
# transits masked, per-orbit-segment cubic Legendre baseline + cos/sin(2 pi phi), cos/sin(4 pi phi); jackknife errors
# over sectors. usage: s_ellip.py <TIC> <src> [inject_ppm]
import sys, numpy as np
from numpy.polynomial import legendre as L
from common import *
tic = int(sys.argv[1]); src = sys.argv[2]; injA = float(sys.argv[3]) * 1e-6 if len(sys.argv) > 3 else 0.0
tg = target(tic); P, T0, D = tg['P'], tg['T0'], tg['dur_h'] / 24
r = raw(tic, src)
if r is None: sys.exit()
t, f, s = r['t'], r['f'], r['s']; ph = ((t - T0) / P) % 1; x = (ph + 0.5) % 1 - 0.5
f = f * (1 - injA * np.cos(4 * np.pi * ph))
keep = np.abs(x * P) > 1.0 * D; t, f, s, ph = t[keep], f[keep], s[keep], ph[keep]
# bin to 30 min within each sector (speed; the P/2 signal is >= hours long)
bi = np.floor(t / (30 / 1440)).astype(np.int64); key = bi * 1000 + s; _, iv = np.unique(key, return_inverse=True); nb = np.bincount(iv)
t = np.bincount(iv, t) / nb; f = np.bincount(iv, f) / nb; s = np.round(np.bincount(iv, s) / nb).astype(int); ph = ((t - T0) / P) % 1
# segments: split at gaps > 1 d; also cap segment length at 4 P so the cubic can't absorb the P/2 signal... and require >= 1 P
seg = np.r_[0, np.cumsum(np.diff(t) > 1.0)]
cols = []
for k in np.unique(seg):
    m = seg == k; tt = t[m]; u = 2 * (tt - tt.min()) / max(np.ptp(tt), 1e-3) - 1
    for o in range(4):
        c = np.zeros(len(t)); c[m] = L.legval(u, [0] * o + [1]); cols.append(c)
H = np.vstack([np.cos(2 * np.pi * ph), np.sin(2 * np.pi * ph), np.cos(4 * np.pi * ph), np.sin(4 * np.pi * ph)]).T
A = np.hstack([np.array(cols).T, H])
def solve(mask):
    Am = A[mask]; kc = np.any(Am != 0, axis=0); c, *_ = np.linalg.lstsq(Am[:, kc], f[mask], rcond=None)
    full = np.zeros(A.shape[1]); full[kc] = c; return full
c = solve(np.ones(len(t), bool)); rr = f - A @ c; sd = 1.4826 * np.median(np.abs(rr)); good = np.abs(rr) < 5 * sd; c = solve(good)
secs = np.unique(s); J = np.array([solve(good & (s != sec))[-4:] for sec in secs]); n = len(secs)
jk = np.sqrt((n - 1) / n * np.sum((J - J.mean(0)) ** 2, axis=0))
names = ['cos1(reflection,-)', 'sin1(beaming)', 'cos2(ellipsoidal,-)', 'sin2']
res = {nm: dict(ppm=float(c[-4 + i] * 1e6), err_ppm=float(jk[i] * 1e6)) for i, nm in enumerate(names)}
res.update(A_ell_ppm=float(-c[-2] * 1e6), A_ell_err_ppm=float(jk[2] * 1e6), inject_ppm=injA * 1e6, src=src, n_sectors=int(n), npts=int(good.sum()))
print(tic, src, json.dumps(res))
save(tic, f'ellip_{src}_inj{int(round(injA * 1e6))}.json', res)
