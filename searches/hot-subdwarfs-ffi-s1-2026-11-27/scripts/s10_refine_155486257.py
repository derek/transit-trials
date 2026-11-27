"""Step 10: TIC 155486257 by hand: refine the eclipse period (dispersion of the 200-bin fold, 2.37-2.39 d),
measure the two eclipse depths, and check alternate-eclipse depths (odd/even at the 1.19-d search period)."""
import sys, os, numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import s03_search as S, wdsearch as ws
tic = 155486257
d = S.lc.lightcurve(tic, 'qlp', sectors=S.SECS[tic]); t, q, sec = d['time'], d['quality'], d['sector']
f = np.full(len(t), np.nan)
for k in ('kspsap_flux', 'det_flux'):
    if k in d: f = np.where(np.isfinite(f), f, np.asarray(d[k], np.float64))
T, Y = [], []
for s in d.sectors:
    m = sec == s; r = ws.prep_sector(t[m], f[m], q[m])
    if r is not None: T.append(r[0]); Y.append(r[1])
T, Y = np.concatenate(T), np.concatenate(Y)
def disp(P, nb=200):
    ph = (T / P) % 1; i = (ph * nb).astype(int)
    s1 = np.bincount(i, Y, nb); s2 = np.bincount(i, Y * Y, nb); n = np.bincount(i, minlength=nb)
    return np.sum(s2 - s1**2 / np.maximum(n, 1))
Ps = np.linspace(2.37, 2.39, 40001); D = np.array([disp(p) for p in Ps]); P = Ps[np.argmin(D)]
ph = (T / P) % 1; nb = 200; i = (ph * nb).astype(int)
b = np.bincount(i, Y, nb) / np.maximum(np.bincount(i, minlength=nb), 1)
j1 = int(np.argmin(b)); bb = b.copy(); bb[[(j1 + k) % nb for k in range(-20, 21)]] = 0; j2 = int(np.argmin(bb))
P2 = P / 2   # the 4 dips at 2.381 d are 2 alternating pairs; deep pair equal (odd/even same) -> orbit = P/2
ph2 = (T / P2) % 1; i2 = (ph2 * 100).astype(int); b2 = np.bincount(i2, Y, 100) / np.maximum(np.bincount(i2, minlength=100), 1)
k1 = int(np.argmin(b2)); c = b2.copy(); c[[(k1 + k) % 100 for k in range(-12, 13)]] = 0; k2 = int(np.argmin(c))
print('orbit P', round(P2, 6), 'primary', round(-b2[k1], 4), 'secondary', round(-b2[k2], 4), 'phase sep', round(((k2 - k1) % 100) / 100, 2))
print('P_best', round(P, 5), 'deep dips at phase', j1 / nb, j2 / nb, 'depths', round(-b[j1], 4), round(-b[j2], 4),
      'separation', round(((j2 - j1) % nb) / nb, 3), 'span d', round(T.max() - T.min(), 1))
# halves of the 2.38-d orbit: the two dips at the 1.19-d search period
fig, ax = plt.subplots(figsize=(8, 3.5)); ax.plot(ph2, Y, ',', color='0.6'); ax.plot((np.arange(100) + .5) / 100, b2, 'r.-')
ax.set_ylim(-0.02, 0.01); ax.set_xlabel(f'phase (P = {P2:.6f} d)'); ax.set_ylabel('relative flux')
ax.set_title(f'TIC {tic}: two unequal eclipses per orbit (QLP, sectors {",".join(map(str, d.sectors))})')
fig.tight_layout(); fig.savefig('figures/tic155486257_eclipses.png', dpi=80)
