"""Step 11: TIC 306247349 joint period with astropy BoxLeastSquares on sectors 37-100 (sector 36 left out: its
3x3-pixel light curve scatters ~8% from a bad background; see s10 output), each sector weighted by its own scatter.
Then odd/even at the best period and at twice it, the phase-0.5 level, and the fold in 60 bins."""
import sys, os, numpy as np
from astropy.timeseries import BoxLeastSquares
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import wdsearch as ws
TIC = 306247349
z = np.load(f'results/lc/{TIC}.npz'); t, f, q, sec = z['time'], z['flux'].astype(float), z['quality'], z['sector']
T, Y, W, S = [], [], [], []
for s in np.unique(sec):
    if s == 36: continue
    m = sec == s; r = ws.prep_sector(t[m], f[m], q[m])
    if r is None: continue
    T.append(r[0]); Y.append(r[1]); W.append(np.full(len(r[0]), r[3])); S.append(np.full(len(r[0]), s))
T, Y, E, S = map(np.concatenate, (T, Y, W, S))
bls = BoxLeastSquares(T, Y, dy=E)
P = np.linspace(0.14300, 0.14315, 3001)
res = bls.power(P, [8 / 1440, 12 / 1440, 16 / 1440, 20 / 1440], objective='snr')
i = np.argmax(res.power); Pb, D, t0 = res.period[i], res.duration[i], res.transit_time[i]
print(f'best P {Pb:.7f} d  dur {D*1440:.1f} min  t0 {t0:.5f} BTJD  depth {res.depth[i]*100:.3f}% +- {res.depth_err[i]*100:.3f}  snr {res.power[i]:.1f}')
half = P[np.abs(P - Pb) < 2e-5]; pk = res.power[np.abs(P - Pb) < 2e-5]
ok = half[pk > pk.max() - 1]; print('P range within 1 snr of peak:', ok.min(), ok.max())
st = bls.compute_stats(Pb, D, t0)
print('odd/even depth %:', np.round(np.array(st['depth_odd']) * 100, 3), np.round(np.array(st['depth_even']) * 100, 3))
print('depth at phase 0.5 (%):', np.round(np.array(st['depth_half']) * 100, 3), ' depth at 2P / half-period check', np.round(np.array(st['depth_phased']) * 100, 3))
for s in np.unique(S):
    m = S == s; st2 = BoxLeastSquares(T[m], Y[m], dy=E[m]).compute_stats(Pb, D, t0)
    print('sector', s, 'depth %', round(st2['depth'][0] * 100, 3), '+-', round(st2['depth'][1] * 100, 3), ' odd', round(st2['depth_odd'][0] * 100, 3), ' even', round(st2['depth_even'][0] * 100, 3))
ph = ((T - t0) / Pb + 0.5) % 1 - 0.5; nb = 60
w = 1 / E**2
b = [np.sum((Y * w)[(ph >= -0.5 + k / nb) & (ph < -0.5 + (k + 1) / nb)]) / np.sum(w[(ph >= -0.5 + k / nb) & (ph < -0.5 + (k + 1) / nb)]) for k in range(nb)]
print('fold %:', ' '.join(f'{-0.5 + (k + .5) / nb:+.2f}:{v * 100:+.3f}' for k, v in enumerate(b)))
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
fig, ax = plt.subplots(1, 2, figsize=(11, 3.6))
ax[0].plot(ph, Y * 100, ',', color='0.6'); ax[0].plot(-0.5 + (np.arange(nb) + .5) / nb, np.array(b) * 100, 'r.-'); ax[0].set_ylim(-1.2, 0.6)
ax[0].set_xlabel(f'phase at P = {Pb:.6f} d'); ax[0].set_ylabel('flux change (%)'); ax[0].set_title(f'TIC {TIC}, TESScut 3x3 px, sectors 37-100')
ph2 = ((T - t0) / (2 * Pb) + 0.25) % 1 - 0.25; b2 = [np.sum((Y * w)[(ph2 >= -0.25 + k / nb) & (ph2 < -0.25 + (k + 1) / nb)]) / np.sum(w[(ph2 >= -0.25 + k / nb) & (ph2 < -0.25 + (k + 1) / nb)]) for k in range(nb)]
ax[1].plot(-0.25 + (np.arange(nb) + .5) / nb, np.array(b2) * 100, 'b.-'); ax[1].set_xlabel('phase at 2P (dips at 0 and 0.5)'); ax[1].set_title('odd/even check')
fig.tight_layout(); fig.savefig(f'figures/tic{TIC}_fold.png', dpi=80)
