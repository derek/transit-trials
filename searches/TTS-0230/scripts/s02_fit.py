"""Gaia DR4 epoch speeds of TIC 99146025: blind period search, scrambled-data check, fit at the TESS ephemeris,
companion mass. Rule in data/RULE_WRITTEN_FIRST.md. Usage: s02_fit.py (from the repo root)."""
import json, numpy as np, pyarrow.parquet as pq
from scipy.optimize import minimize, brentq
D = 'searches/TTS-0230/data/'
d = pq.read_table(D + 'gaia_dr4_epoch_rv_2931066178799941888.parquet').to_pandas()
ok = d.rv_validity_flag & (d.outlier_status == 0) & d.radial_velocity.notna()
t = d.obs_time_rv[ok].to_numpy() + 2455197.5 - 2457000.0          # BTJD (TCB vs TDB ~seconds, ignored)
v = d.radial_velocity[ok].to_numpy().astype(float); e = d.radial_velocity_error[ok].to_numpy().astype(float)
eph = json.load(open('searches/TTS-0224/data/tess_ephemeris.json')); P0, T0 = eph['P'], eph['T0_btjd']
n = len(t); print(n, 'valid epochs, BTJD', t.min().round(1), '-', t.max().round(1))

class SinePower:
    """weighted chi2 drop of v = c + a cos + b sin over a constant, for every frequency at once
    (the 3x3 normal matrices depend only on times and weights, so scrambled speeds reuse them)"""
    def __init__(self, tt, w, freqs):
        ph = 2*np.pi*np.outer(tt, freqs); self.C, self.S = np.cos(ph), np.sin(ph); self.w = w
        A = np.empty((len(freqs), 3, 3)); C, S = self.C, self.S
        A[:, 0, 0] = w.sum(); A[:, 0, 1] = A[:, 1, 0] = w @ C; A[:, 0, 2] = A[:, 2, 0] = w @ S
        A[:, 1, 1] = w @ C**2; A[:, 2, 2] = w @ S**2; A[:, 1, 2] = A[:, 2, 1] = w @ (C*S)
        self.Ai = np.linalg.inv(A)
    def __call__(self, vv):
        w = self.w; wv = w*vv; b = np.stack([np.full(self.C.shape[1], wv.sum()), wv @ self.C, wv @ self.S], 1)
        drop = np.einsum('fi,fij,fj->f', b, self.Ai, b) - wv.sum()**2/w.sum()
        tot = np.sum(w*vv**2) - wv.sum()**2/w.sum()
        return drop / tot
def sine_power(tt, vv, w, freqs):
    return SinePower(tt, w, freqs)(vv)

base = (t.max() - t.min()); df = 1 / base / 10
freqs = np.arange(1/60, 1/0.3, df)

# 2) fit at TESS ephemeris: v = g + K * sin(2pi(t-T0)/P - phi); phi = 0 means speed crosses its middle at mid-dip
#    sign convention: at mid-dip (companion in front) the big star moves across our line of sight, speed = g.
def nll(p, tt=t, vv=v):
    g, K, phi, lj = p; j = np.exp(lj)
    m = g + K*np.sin(2*np.pi*(tt - T0)/P0 - phi); s2 = e**2 + j**2
    return 0.5*np.sum((vv - m)**2/s2 + np.log(2*np.pi*s2))
best = min((minimize(nll, [np.median(v), 25, ph, np.log(10)], method='Nelder-Mead', options={'maxiter': 20000, 'xatol': 1e-6, 'fatol': 1e-8}) for ph in np.linspace(-3, 3, 7)), key=lambda r: r.fun)
g, K, phi, lj = best.x
if K < 0: K, phi = -K, phi + np.pi
phi = (phi + np.pi) % (2*np.pi) - np.pi
jit = np.exp(lj)
# errors from numerical Hessian
from numpy.linalg import inv
def hess(f, x, h=1e-4):
    k = len(x); H = np.zeros((k, k))
    for i in range(k):
        for j in range(k):
            xpp = x.copy(); xpp[i] += h; xpp[j] += h; xpm = x.copy(); xpm[i] += h; xpm[j] -= h
            xmp = x.copy(); xmp[i] -= h; xmp[j] += h; xmm = x.copy(); xmm[i] -= h; xmm[j] -= h
            H[i, j] = (f(xpp) - f(xpm) - f(xmp) + f(xmm)) / (4*h*h)
    return H
cov = inv(hess(nll, np.array([g, K, phi, lj]))); eg, eK, ephi, elj = np.sqrt(np.diag(cov))
null_fit = minimize(lambda p: nll([p[0], 0, 0, p[1]]), [np.median(v), np.log(20)], method='Nelder-Mead')
print(f'fit: gamma {g:.2f}+-{eg:.2f} km/s, K {K:.2f}+-{eK:.2f} km/s, phase offset {phi/(2*np.pi):+.3f}+-{ephi/(2*np.pi):.3f} orbit, jitter {jit:.1f} km/s; delta lnL vs flat {null_fit.fun-best.fun:.1f}')

SP = SinePower(t, 1/(e**2 + jit**2), freqs)
pw = SP(v); i = np.argmax(pw); Pbest = 1/freqs[i]
# refine
ff = np.linspace(freqs[i]-df, freqs[i]+df, 401); pr = sine_power(t, v, 1/(e**2+jit**2), ff); Pbest = 1/ff[np.argmax(pr)]; pmax = pr.max()
top = np.argsort(pw)[::-1]; others = []
for k in top:
    p = 1/freqs[k]
    if all(abs(p-o)/o > 0.01 for o in others + [Pbest]): others.append(p)
    if len(others) == 3: break
print(f'blind strongest period {Pbest:.5f} d (power {pmax:.3f}); next distinct peaks {[round(o,4) for o in others]}')
rel = min(abs(Pbest - P0)/P0, abs(Pbest - P0/2)/(P0/2), abs(Pbest - 2*P0)/(2*P0))

rng = np.random.default_rng(20261207); NS = 2000; beat = 0; smax = []
for s in range(NS):
    m = SP(rng.permutation(v)).max(); smax.append(m); beat += m >= pmax
print(f'scrambled copies reaching the real peak: {beat} of {NS}; scrambled max power median {np.median(smax):.3f}, 99.9th pct {np.quantile(smax, 0.999):.3f}')

# 3) companion mass: f(M) = P K^3 (1-e^2)^1.5 / (2 pi G) = (M2 sin i)^3 / (M1+M2)^2 ; edge-on sin i = 1
G = 6.674e-11; Msun = 1.989e30; Mj = 1.898e27; day = 86400
def m2(Kkms, M1):
    fm = P0*day*(Kkms*1e3)**3/(2*np.pi*G)/Msun
    return brentq(lambda x: x**3/(M1+x)**2 - fm, 1e-6, 10)
M1, eM1 = 1.37, 0.2*1.37
draws = [m2(k, m1) for k, m1 in zip(rng.normal(K, eK, 20000), rng.normal(M1, eM1, 20000)) if k > 0 and m1 > 0.3]
lo, med, hi = np.quantile(draws, [0.025, 0.5, 0.975])
print(f'companion mass {med:.3f} Msun (95% {lo:.3f}-{hi:.3f}) = {med*Msun/Mj:.0f} Jupiter masses (95% {lo*Msun/Mj:.0f}-{hi*Msun/Mj:.0f})')
# planet comparison: a 1 Jupiter-mass planet's swing
Kj = (2*np.pi*G/(P0*day))**(1/3) * Mj / ((M1*Msun)**(2/3)) / 1e3
print(f'a Jupiter-mass companion would swing {Kj*1000:.0f} m/s')

r1 = rel < 0.001 and beat / NS < 0.001
r2 = lo > 0.08
# the speed crosses its middle twice an orbit; at mid-dip the big star must be moving from away to toward us
# (companion in front, then receding), i.e. phase offset -0.5 or +0.5 in this sine convention. Rule 3 asks only
# for a crossing within 0.1 orbit of mid-dip; the direction is reported too.
fph = phi/(2*np.pi); cross = min(abs(fph), 0.5 - abs(fph)); falling = abs(fph) > 0.25
print(f'speed crosses its middle {cross:.3f} orbit from mid-dip; falling at mid-dip (expected for a companion in front): {falling}')
r3 = cross < 0.1
res = dict(n_valid=int(n), btjd_range=[float(t.min()), float(t.max())], tess_P=P0, tess_T0=T0,
           blind_best_P=float(Pbest), blind_rel_offset=float(rel), blind_power=float(pmax), next_peaks=[float(o) for o in others],
           scrambled_beat=int(beat), scrambled_n=NS, scrambled_p999=float(np.quantile(smax, 0.999)), scrambled_median=float(np.median(smax)), K_kms=float(K), K_err=float(eK), gamma_kms=float(g), gamma_err=float(eg),
           phase_offset_orbits=float(phi/(2*np.pi)), phase_err_orbits=float(ephi/(2*np.pi)), jitter_kms=float(jit),
           dlnL_vs_flat=float(null_fit.fun - best.fun), M1_msun=M1, M1_err=eM1,
           M2_msun=[float(lo), float(med), float(hi)], M2_mjup=[float(lo*Msun/Mj), float(med*Msun/Mj), float(hi*Msun/Mj)],
           K_jupiter_ms=float(Kj*1000), rule1=bool(r1), rule2=bool(r2), rule3=bool(r3),
           crossing_offset_orbits=float(cross), falling_at_mid_dip=bool(falling), verdict='two stars' if (r1 and r2 and r3) else ('not measured' if not r1 else 'open'))
json.dump(res, open(D + 'rv_result.json', 'w'), indent=1)
np.savez('/tmp/rv/_plot.npz', t=t, v=v, e=e, freqs=freqs, pw=pw)
print('RULE', r1, r2, r3, '->', res['verdict'])
