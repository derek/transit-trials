"""Why classify.py said 4.6 ppt at 2P but the joint fit says 0.4: single-term fit at 2P with and without the P wave removed first."""
import sys, numpy as np
sys.path.insert(0, '../../tools'); import hunt_kit as hk
L, src = hk.load(30989907)
t = np.asarray(L['t'], float); f = np.asarray(L['f'], float); s = np.asarray(L['s']); q = np.asarray(L['q'])
m = np.isfinite(t) & np.isfinite(f) & (q == 0); t, f, s = t[m], f[m], s[m]
for u in np.unique(s): f[s == u] /= np.nanmedian(f[s == u])
P = 0.07386
def one(Pp, y):
    A = np.c_[np.ones_like(t), np.sin(2*np.pi*t/Pp), np.cos(2*np.pi*t/Pp)]; c = np.linalg.lstsq(A, y, rcond=None)[0]; return np.hypot(c[1], c[2]), A @ c
a1, mod1 = one(P, f)
print('P wave ppt', round(1e3*a1, 2))
print('2P single-term on raw (classify.py way):', round(1e3*one(2*P, f)[0], 2))
print('2P single-term after removing the P wave:', round(1e3*one(2*P, f-mod1+1)[0], 2))
for x in (1.05, 1.1, 0.9, 0.95): print(f'control period {2*P*x:.5f} raw:', round(1e3*one(2*P*x, f)[0], 2), ' cleaned:', round(1e3*one(2*P*x, f-mod1+1)[0], 2))
print('sectors', np.unique(s), 'median cadence d', np.median(np.diff(t)))
