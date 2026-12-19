"""Fold TIC 30989907 at 2x its found wave period (0.14772 d): are the two humps per orbit equal? Control: same fit at 3.37x P (no signal expected)."""
import sys, numpy as np, pandas as pd
sys.path.insert(0, '../../tools'); import hunt_kit as hk
L, src = hk.load(30989907)
t = np.asarray(L['t'], float); f = np.asarray(L['f'], float); s = np.asarray(L['s']); q = np.asarray(L['q'])
m = np.isfinite(t) & np.isfinite(f) & (q == 0); t, f, s = t[m], f[m], s[m]
for u in np.unique(s): f[s == u] /= np.nanmedian(f[s == u])
P = 0.07386
def fit(Pp, k):
    A = [np.ones_like(t)]
    for j in k: A += [np.sin(2*np.pi*j*t/Pp), np.cos(2*np.pi*j*t/Pp)]
    A = np.array(A).T; c = np.linalg.lstsq(A, f, rcond=None)[0]; return c, A, A @ c
def amps(Pp): 
    c, *_ = fit(Pp, [1, 2]); return np.hypot(c[1], c[2]), np.hypot(c[3], c[4])
a_orb, a_hump = amps(2*P)   # a_orb = once-per-orbit term (odd/even difference), a_hump = twice-per-orbit
rng = np.random.default_rng(1); c, A, mod = fit(2*P, [1, 2]); res = f - mod
boot = []
for _ in range(300):
    # resample residuals by sector blocks of 1 day
    blk = np.floor(t).astype(int); ub = np.unique(blk); idx = np.concatenate([np.where(blk == b)[0] for b in rng.choice(ub, len(ub))])
    r = np.zeros_like(res); r[:len(idx)] = res[idx][:len(res)]
    cc = np.linalg.lstsq(A, mod + r[:len(mod)], rcond=None)[0]; boot.append(np.hypot(cc[1], cc[2]))
ctrl = [amps(2*P*x)[0] for x in (1.07, 1.13, 1.21, 0.93, 0.87)]
print(dict(src=src, n=len(t), orbit_term_ppt=round(1e3*a_orb, 2), hump_term_ppt=round(1e3*a_hump, 2), boot_orbit_term_ppt_mean=round(1e3*np.mean(boot), 2), boot_sd=round(1e3*np.std(boot), 2), control_orbit_terms_ppt=[round(1e3*x, 2) for x in ctrl]))
ph = ((t % (2*P))/(2*P)); b = np.linspace(0, 1, 21); mid = 0.5*(b[1:]+b[:-1]); pm = [np.median(f[(ph >= b[i]) & (ph < b[i+1])]) for i in range(20)]
print('binned fold (ppt):', [round(1e3*(x-1), 1) for x in pm])
