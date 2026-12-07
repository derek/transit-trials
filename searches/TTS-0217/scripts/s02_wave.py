"""What is the wave? Eclipses masked (s01). Refine the strongest period over all sectors, then fold at P_w, 2 P_w and
4 P_w (TTS-0194 quoted 1.69 d ~ 4 x 0.4236 d) and fit 4 harmonics of 2 P_w: a contact pair at 2 P_w shows
two dips per cycle and odd harmonics from unequal minima; a pulsator or spotted star shows a single wave at P_w.
Block bootstrap over sectors' 2P_w cycles for errors. Measures only."""
import json, numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from astropy.timeseries import LombScargle
t, f, s = np.load('data/lc.npy'); A = json.load(open('data/lc_analysis.json'))
P, T0, phs = A['P_ecl'], A['T0'], A['secondary_phase']
pp = ((t - T0) / P + 0.25) % 1 - 0.25; ecl = (np.abs(pp) < 0.02) | (np.abs(pp - phs) < 0.02)
t, f, s = t[~ecl], f[~ecl], s[~ecl]
# clip 5 sigma
r = f - np.median(f); mad = 1.4826 * np.median(np.abs(r)); k = np.abs(r) < 5 * mad; t, f, s = t[k], f[k], s[k]
fr = np.linspace(1 / 0.4245, 1 / 0.4228, 20001); pw = LombScargle(t, f).power(fr); Pw = 1 / fr[np.argmax(pw)]
print('refined P_w', Pw)
# periodogram picture 0.1-10 d
frq = np.linspace(0.1, 12, 60000); pwr = LombScargle(t, f).power(frq)
top = np.argsort(pwr)[::-1]; peaks = []
for i in top:
    if all(abs(frq[i] - q) > 0.01 for q in peaks): peaks.append(frq[i])
    if len(peaks) == 8: break
out = dict(P_w=float(Pw), top_peaks=[dict(period=float(1 / q), power=float(pwr[np.argmin(abs(frq - q))])) for q in peaks])
for q in out['top_peaks']: print('peak P=%.5f pow %.4f' % (q['period'], q['power']))
def design(tt, PP, nh):
    w = 2 * np.pi * tt / PP; return np.column_stack([np.ones_like(tt)] + [g(j * w) for j in range(1, nh + 1) for g in (np.cos, np.sin)])
def fit(tt, ff, PP, nh=4):
    c, *_ = np.linalg.lstsq(design(tt, PP, nh), ff, rcond=None); return {j: float(np.hypot(c[2 * j - 1], c[2 * j])) for j in range(1, nh + 1)}
# harmonics of 4 P_w (so P_w is harmonic 4, 2P_w is harmonic 2): sub-harmonics 1,2,3 test whether alternate cycles differ
rng = np.random.default_rng(217)
res = {}
for lab, PP, nh in (('2Pw', 2 * Pw, 4), ('4Pw', 4 * Pw, 8)):
    base = fit(t, f, PP, nh)
    cyc = np.floor(t / PP).astype(int); ids = np.unique(cyc); boots = []
    groups = {i: np.where(cyc == i)[0] for i in ids}
    for b in range(200):
        pick = rng.choice(ids, len(ids)); sel = np.concatenate([groups[i] for i in pick]); boots.append(fit(t[sel], f[sel], PP, nh))
    # noise floor for an amplitude: fit at a random unrelated period
    nulls = [fit(t, f, PP * x, nh) for x in rng.uniform(1.07, 1.6, 30)]
    res[lab] = dict(P=float(PP), amp_ppm={j: round(base[j] * 1e6) for j in base},
                    boot_sd_ppm={j: round(np.std([bb[j] for bb in boots]) * 1e6) for j in base},
                    null_amp_95pct_ppm={j: round(np.percentile([n[j] for n in nulls], 95) * 1e6) for j in base})
    print(lab, json.dumps(res[lab]))
out['harmonics'] = res
fig, ax = plt.subplots(1, 3, figsize=(15, 4))
for a, (lab, PP) in zip(ax, (('P_w', Pw), ('2 P_w', 2 * Pw), ('4 P_w', 4 * Pw))):
    nb = 50 if PP < 1 else 80; ph = (t / PP) % 1; bb = (ph * nb).astype(int)
    y = [np.median(f[bb == i]) for i in range(nb)]; e = [1.2533 * np.std(f[bb == i]) / np.sqrt((bb == i).sum()) for i in range(nb)]
    a.errorbar(np.arange(nb) / nb, np.array(y) * 1e6, np.array(e) * 1e6, fmt='o', ms=3); a.set_title(f'eclipses masked, folded at {lab} = {PP:.5f} d')
    a.set_xlabel('phase'); a.set_ylabel('brightness change (ppm)')
fig.tight_layout(); fig.savefig('data/wave_fold.png', dpi=90)
json.dump(out, open('data/wave.json', 'w'), indent=1)
