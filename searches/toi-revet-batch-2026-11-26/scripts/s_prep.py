# Detrended light curves (wotan biweight, window 3x duration but >= 0.75 d, transits masked), QLP and TESS-SPOC.
import sys, numpy as np, os
from common import *
from wotan import flatten
tic = int(sys.argv[1]); tg = target(tic); P, T0, D = tg['P'], tg['T0'], tg['dur_h'] / 24
win = max(0.75, 3 * D); out = {}
for src in ['qlp', 'tess-spoc']:
    r = raw(tic, src)
    if r is None: out[src] = 'no data'; continue
    t, f, s = r['t'], r['f'], r['s']; T_, F_, S_, C_ = [], [], [], []
    for sec in np.unique(s):
        m = s == sec; ts, fs = t[m], f[m]
        intr = np.abs(phase(ts, P, T0)) < 1.0 * max(D, 0.1)
        tr = flatten(ts, np.where(intr, np.nan, fs), method='biweight', window_length=win, return_trend=True)[1]
        ok = np.isfinite(tr)
        if ok.sum() < 20: continue
        tr = np.where(ok, tr, np.interp(ts, ts[ok], tr[ok])); rr = fs / tr; g = np.isfinite(rr)
        cad = np.median(np.diff(ts))
        T_.append(ts[g]); F_.append(rr[g]); S_.append(np.full(g.sum(), sec)); C_.append(np.full(g.sum(), cad))
    t = np.concatenate(T_); f = np.concatenate(F_); s = np.concatenate(S_); c = np.concatenate(C_)
    sd = 1.4826 * np.median(np.abs(f - np.median(f))); k = (f - 1 < 5 * sd) & (f - 1 > -max(6 * sd, 3 * tg['depth_ppm'] * 1e-6))
    np.savez(os.path.join(wdir(tic), f'lc_{src}.npz'), t=t[k], f=f[k], sector=s[k], cad=c[k])
    out[src] = dict(points=int(k.sum()), sectors=sorted(set(int(x) for x in s)), robust_sd_ppm=float(sd * 1e6), window_d=win, fetched_utc=r['fetched'])
    print(src, out[src])
save(tic, 'prep.json', out)
