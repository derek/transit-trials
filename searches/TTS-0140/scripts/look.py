"""By-eye look at TIC 8676350 at 0.66555 d (TTS-0140): folded light curve, dip depth per data chunk (first half vs
second half, and per chunk), the same dip-depth measurement at 300 random trial periods with no dip (how often this
busy star gives a dip that deep by chance), and how the period relates to the 0.918 d spin and the star's other
signals. Information only; no test or cutoff changes. Adapted from searches/TTS-0135/scripts/look.py.
  cd work && python3 look.py   -> look_8676350.json, fold_8676350.png"""
import json, numpy as np
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
import gates
gates.load('periodic_gates', 8)          # same v8 cleaning switch as the search (TTS-0139)
from transit import data, periodic
tic = 8676350; P = 0.6655483460441584; t0 = 1956.441478832207; D = 0.672 / 24
PROT = 0.918
OTHER = [0.3420418, 0.5102242, 0.5129469, 0.8429903, 0.8540981, 1.1979950]
L = data.load(tic); st = data.star(tic)
t, f, sd, _ = periodic.prep(L, star=st)
print('points', len(t), 'span', round(t.min(), 1), round(t.max(), 1), 'sd', sd)

def dip(t, f, P, t0, D):
    """Mean depth (ppm) of points inside the dip window, its error, and the S/N."""
    x = (((t - t0) / P + 0.5) % 1 - 0.5) * P
    m = np.abs(x) < D / 2
    if m.sum() < 5:
        return np.nan, np.nan, np.nan, int(m.sum())
    d = float(np.mean(1 - f[m])); e = sd / np.sqrt(m.sum())
    return d * 1e6, e * 1e6, d / e, int(m.sum())

d_all = dip(t, f, P, t0, D); print('all data: depth %.0f ppm +- %.0f, S/N %.2f, n %d' % d_all)
# chunks (sectors or groups of sectors split at gaps > 5 d)
gaps = np.where(np.diff(t) > 5)[0]; starts = np.r_[0, gaps + 1]; ends = np.r_[gaps + 1, len(t)]
chunks = []
for s, e in zip(starts, ends):
    if e - s < 300: continue
    r = dip(t[s:e], f[s:e], P, t0, D)
    chunks.append(dict(start=round(float(t[s]), 1), end=round(float(t[e - 1]), 1), n=int(e - s), depth_ppm=r[0], err_ppm=r[1], snr=r[2]))
    print('chunk %.1f-%.1f n=%d depth %.0f +- %.0f ppm S/N %.2f' % (t[s], t[e - 1], e - s, r[0], r[1], r[2]))
mid = np.median(t)
h1 = dip(t[t < mid], f[t < mid], P, t0, D); h2 = dip(t[t >= mid], f[t >= mid], P, t0, D)
print('first half %.0f +- %.0f (S/N %.2f); second half %.0f +- %.0f (S/N %.2f)' % (h1[0], h1[1], h1[2], h2[0], h2[1], h2[2]))
# chance: the same measurement at random trial periods/phases, nowhere near the signal or the star's other periods
rng = np.random.default_rng(1); vals = []
avoid = [P, PROT] + OTHER
while len(vals) < 300:
    Pt = rng.uniform(0.5, 0.95)
    if min(abs(Pt / a - 1) for a in avoid) < 0.01: continue
    vals.append(dip(t, f, Pt, rng.uniform(t.min(), t.min() + Pt), D)[2])
vals = np.array(vals)
frac = float(np.mean(vals >= d_all[2]))
print('trial S/N: median %.2f, 16-84%% %.2f-%.2f, 95th %.2f; fraction >= observed %.2f: %d/%d' % (
    np.median(vals), *np.percentile(vals, [16, 84]), np.percentile(vals, 95), d_all[2], int((vals >= d_all[2]).sum()), len(vals)))
# period relations: P/Prot and beat frequencies with the spin and the other signals
rel = []
for name, Q in [('spin', PROT)] + [(f'signal {o:.4f}', o) for o in OTHER]:
    rel.append(dict(other=name, ratio=P / Q, beat_plus=1 / abs(1 / P + 1 / Q), beat_minus=1 / abs(1 / P - 1 / Q) if abs(1 / P - 1 / Q) > 1e-9 else None))
    print('%-16s P/Q %.4f  1/(1/P+1/Q) %.4f d  1/|1/P-1/Q| %s d' % (name, P / Q, rel[-1]['beat_plus'], '%.4f' % rel[-1]['beat_minus'] if rel[-1]['beat_minus'] else '-'))
print('points >5 sd high', int(np.sum(f - 1 > 5 * sd)), ' >5 sd low', int(np.sum(1 - f > 5 * sd)))
fig, ax = plt.subplots(2, 1, figsize=(9, 7))
xp = ((t - t0) / P + 0.5) % 1 - 0.5
bins = np.linspace(-0.5, 0.5, 101); idx = np.digitize(xp, bins) - 1
bm = np.array([np.mean(f[idx == k]) if np.any(idx == k) else np.nan for k in range(100)])
ax[0].plot(xp * P * 24, (f - 1) * 1e6, ',', color='0.75'); ax[0].plot((bins[:-1] + 0.005) * P * 24, (bm - 1) * 1e6, 'o-', ms=3)
ax[0].set_ylim(-2500, 2000); ax[0].set_xlabel('hours from dip'); ax[0].set_ylabel('ppm'); ax[0].set_title(f'TIC {tic} folded at {P:.5f} d')
ax[1].hist(vals, 40); ax[1].axvline(d_all[2], color='r', label=f'at the signal period ({d_all[2]:.2f})')
ax[1].set_xlabel('dip S/N at random trial periods (no planted dip)'); ax[1].legend()
plt.tight_layout(); plt.savefig('fold_8676350.png', dpi=110)
json.dump(dict(tic=tic, P=P, t0=t0, dur_h=D * 24, all=dict(depth_ppm=d_all[0], err_ppm=d_all[1], snr=d_all[2], n=d_all[3]),
               halves=dict(first=list(h1), second=list(h2)), chunks=chunks,
               trial_snr=dict(median=float(np.median(vals)), p16_84=list(map(float, np.percentile(vals, [16, 84]))),
                              p95=float(np.percentile(vals, 95)), frac_ge_obs=frac, n=int(len(vals))),
               relations=rel), open('look_8676350.json', 'w'), indent=1, default=float)
print('LOOK DONE')
