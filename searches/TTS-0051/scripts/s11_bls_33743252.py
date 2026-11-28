"""Step 11: TIC 33743252 (Gaia DR3 2943004023214007424, VSX 'VAR' P 0.488362 d), the one real star above this slice's
own upside-down level. Joint astropy BoxLeastSquares near the search period (0.244173 d) on all usable sectors,
each sector weighted by its own scatter; odd/even depths at that period (= the two halves of VSX's 0.488 d),
depth at phase 0.5, per-sector depths, and a 100-bin fold at 2 x P for the figure. Usage: python3 s11_bls_33743252.py"""
import sys, os, numpy as np
from astropy.timeseries import BoxLeastSquares
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import wdsearch as ws
TIC = 33743252
z = np.load(f'results/lc/{TIC}.npz'); t, f, q, sec = z['time'], z['flux'].astype(float), z['quality'], z['sector']
T, Y, W, S = [], [], [], []
for s in np.unique(sec):
    m = sec == s
    if np.nanmedian(f[m]) <= 0: continue
    r = ws.prep_sector(t[m], f[m], q[m])
    if r is None: continue
    T.append(r[0]); Y.append(r[1]); W.append(np.full(len(r[0]), r[3])); S.append(np.full(len(r[0]), s))
T, Y, E, S = map(np.concatenate, (T, Y, W, S))
print('sectors', np.unique(S), 'points', len(T))
bls = BoxLeastSquares(T, Y, dy=E)
P = np.linspace(0.2440, 0.2443, 3001)
res = bls.power(P, [10 / 1440, 15 / 1440, 20 / 1440, 25 / 1440, 30 / 1440, 40 / 1440], objective='snr')
i = np.argmax(res.power); Pb, D, t0 = res.period[i], res.duration[i], res.transit_time[i]
print(f'best P {Pb:.7f} d  dur {D*1440:.1f} min  t0 {t0:.5f} BTJD  depth {res.depth[i]*100:.3f}% +- {res.depth_err[i]*100:.3f}  snr {res.power[i]:.1f}')
st = bls.compute_stats(Pb, D, t0)
print('odd/even depth % (value, err):', np.round(np.array(st['depth_odd']) * 100, 3), np.round(np.array(st['depth_even']) * 100, 3))
print('depth at phase 0.5 (%):', np.round(np.array(st['depth_half']) * 100, 3))
for s in np.unique(S):
    m = S == s; st2 = BoxLeastSquares(T[m], Y[m], dy=E[m]).compute_stats(Pb, D, t0)
    print('sector', s, 'depth %', round(st2['depth'][0] * 100, 3), '+-', round(st2['depth'][1] * 100, 3), ' odd', round(st2['depth_odd'][0] * 100, 3), ' even', round(st2['depth_even'][0] * 100, 3))
P2 = 2 * Pb; ph = ((T - t0) / P2 + 0.25) % 1 - 0.25; nb = 100
w = 1 / E**2; edges = np.linspace(-0.25, 0.75, nb + 1); idx = np.digitize(ph, edges) - 1
yb = np.array([np.sum(w[idx == k] * Y[idx == k]) / np.sum(w[idx == k]) for k in range(nb)])
c = (edges[:-1] + edges[1:]) / 2
print('fold at 2P, 100 bins (phase, rel flux %):'); print(' '.join(f'{a:.2f}:{(b-1)*100:+.2f}' for a, b in zip(c, yb)))
out = np.median(Y[(np.abs(ph) > 0.08) & (np.abs(ph - 0.5) > 0.08)])
print('out-of-eclipse median', out, ' scatter of out-of-eclipse bins %', np.std(yb[(np.abs(c) > 0.08) & (np.abs(c - 0.5) > 0.08)]) * 100)
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
fig, ax = plt.subplots(figsize=(8, 4))
ax.plot(ph, (Y - 1) * 100, ',', color='0.7', alpha=0.4); ax.plot(c, (yb - 1) * 100, 'o-', ms=3, color='C0')
ax.set_xlabel(f'phase at 2 x {Pb:.6f} d = {P2:.6f} d'); ax.set_ylabel('relative flux in 3x3-px aperture (%)')
ax.set_ylim(np.percentile((Y - 1) * 100, 0.5) - 0.5, np.percentile((Y - 1) * 100, 99.5) + 0.5)
ax.set_title(f'TIC {TIC} TESScut, sectors {",".join(map(str, np.unique(S)))}')
os.makedirs('figures', exist_ok=True); fig.tight_layout(); fig.savefig(f'figures/tic{TIC}_fold.png', dpi=110)
