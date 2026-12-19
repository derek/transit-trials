"""TIC 30989907: refine the wave period finely (coarse grid in classify.py loses phase over 7 yr), then fit the once-per-orbit (odd/even) term at 2P next to the P wave; controls at nearby periods; per-sector."""
import sys, numpy as np
from astropy.timeseries import LombScargle
sys.path.insert(0, '../../tools'); import hunt_kit as hk
L, src = hk.load(30989907)
t = np.asarray(L['t'], float); f = np.asarray(L['f'], float); s = np.asarray(L['s']); q = np.asarray(L['q'])
m = np.isfinite(t) & np.isfinite(f) & (q == 0); t, f, s = t[m], f[m], s[m]
for u in np.unique(s): f[s == u] /= np.nanmedian(f[s == u])
fr = np.linspace(1/0.0740, 1/0.0737, 20000); p = LombScargle(t, f).power(fr); f0 = fr[p.argmax()]; P = 1/f0
print('refined P', P, 'LS power', p.max())
def design(P, ks, tt): 
    A = [np.ones_like(tt)]
    for k in ks: A += [np.sin(2*np.pi*k*tt/P), np.cos(2*np.pi*k*tt/P)]
    return np.array(A).T
def amp(tt, ff, P2, k):  # amplitude of period P2/k term in joint fit with P wave (period P2/2)
    A = design(P2, [1, 2], tt); c = np.linalg.lstsq(A, ff, rcond=None)[0]; return np.hypot(c[1], c[2]), np.hypot(c[3], c[4])
orb, hump = amp(t, f, 2*P, 1)
print('all sectors: once-per-orbit term ppt', round(1e3*orb, 2), ' P wave ppt', round(1e3*hump, 2))
ctrl = []
for x in (1.02, 1.04, 0.98, 0.96, 1.06, 0.94):
    ctrl.append(round(1e3*amp(t, f, 2*P*x, 1)[0], 2))
print('control once-per-orbit terms at nearby periods:', ctrl)
for u in np.unique(s):
    k = s == u; o, h = amp(t[k], f[k], 2*P, 1); print('sector', u, 'orbit term', round(1e3*o, 2), 'P wave', round(1e3*h, 2), 'n', k.sum())
ph = (t % (2*P))/(2*P); b = np.linspace(0, 1, 21); pm = [np.mean(f[(ph >= b[i]) & (ph < b[i+1])]) for i in range(20)]
print('fold at 2P (ppt):', [round(1e3*(x-np.mean(pm)), 1) for x in pm])
