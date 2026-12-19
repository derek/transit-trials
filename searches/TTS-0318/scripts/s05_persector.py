"""Per-sector check of each unmeasured star's wave at its earlier period, with a fine grid (classify.py's grid was too coarse for 4-7 year spans).
Per sector: best Lomb-Scargle peak within +-3% of the input period, amplitude, and the same search at 8 control windows (period x 1.1..2.0, off-signal)."""
import sys, json, numpy as np, pandas as pd
from astropy.timeseries import LombScargle
sys.path.insert(0, '../../tools'); import hunt_kit as hk
S = pd.read_csv('data/sample.csv'); out = []
def amp_at(t, y, f):
    A = np.c_[np.ones_like(t), np.sin(2*np.pi*f*t), np.cos(2*np.pi*f*t)]; c = np.linalg.lstsq(A, y, rcond=None)[0]; return np.hypot(c[1], c[2])
def peak(t, y, P0, w):
    fr = np.linspace(1/(P0*(1+w)), 1/(P0*(1-w)), 400); p = LombScargle(t, y).power(fr); i = p.argmax(); return fr[i], amp_at(t, y, fr[i])
for tic, P0 in zip(S.tic, S.period):
    L, src = hk.load(int(tic), tesscut_dir='data/tesscut_lc')
    t = np.asarray(L['t'], float); f = np.asarray(L['f'], float); s = np.asarray(L['s']); q = np.asarray(L['q'])
    m = np.isfinite(t) & np.isfinite(f) & (q == 0); t, f, s = t[m], f[m], s[m]
    for u in np.unique(s): f[s == u] /= np.nanmedian(f[s == u])
    for mult, label in ((1, 'P'), (2, '2P')):
        P = P0*mult; rows = []
        for u in np.unique(s):
            k = s == u; tt, yy = t[k], f[k]
            if len(tt) < 300: continue
            fo, a = peak(tt, yy, P, 0.03)
            ctrl = [peak(tt, yy, P*x, 0.03)[1] for x in (1.15, 1.3, 1.5, 1.7, 0.85, 0.7, 0.6, 0.5)]
            rows.append((int(u), len(tt), round(1/fo, 5), round(1e3*a, 2), round(1e3*np.mean(ctrl), 2), round(1e3*np.max(ctrl), 2)))
        out.append(dict(tic=int(tic), P_input=P0, tested=label, src=src, sectors=rows))
        print(tic, label, 'sector,n,P_best,amp_ppt,ctrl_mean_ppt,ctrl_max_ppt'); [print('   ', r) for r in rows]
json.dump(out, open('data/persector.json', 'w'), default=float)
