"""C-0009 figure: TIC 372850612's TESS light folded on Gaia DR4's 2.61294-day spectroscopic orbit (two equal eclipses per
orbit plus the smooth stretched-star wave), and the depth of each sector's dips 2018-2024. Writes figures/fold_true_period.png."""
import numpy as np, json, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
d = np.load('searches/TTS-0227/data/lc.npz'); t, f, s = d['t'], d['f'], d['s']
ok = np.isfinite(f); t, f, s = t[ok], f[ok], s[ok]
fn = np.empty_like(f)
for k in np.unique(s): m = s == k; fn[m] = f[m]/np.nanmedian(f[m]) - 1
sh = json.load(open('searches/TTS-0227/data/shape.json')); P2 = 2*sh['P']; T0 = sh['T0_btjd']
ph = ((t - T0)/P2 + 0.25) % 1 - 0.25
b = np.linspace(-0.25, 0.75, 501); i = np.digitize(ph, b)-1
prof = np.array([np.nanmedian(fn[i == j]) for j in range(500)]); mid = (b[:-1]+b[1:])/2
fig, ax = plt.subplots(1, 2, figsize=(11, 4), gridspec_kw=dict(width_ratios=[2, 1]))
ax[0].plot(ph[::7], fn[::7]*100, ',', color='0.75', alpha=0.5); ax[0].plot(mid, prof*100, 'k-', lw=1.2)
ax[0].set_xlabel('position in the 2.613-day orbit'); ax[0].set_ylabel('brightness change (%)'); ax[0].set_ylim(-3.6, 0.8)
ax[0].set_title('TIC 372850612: two equal eclipses per orbit (TESS 2018-2024)', fontsize=10)
ps = sh['per_sector']; ax[1].plot([p['sector'] for p in ps], [p['depth_ppm']/1e4 for p in ps], 'o', ms=4)
ax[1].set_xlabel('TESS sector'); ax[1].set_ylabel('dip depth (%)'); ax[1].set_ylim(2.0, 3.0); ax[1].set_title('depth per sector', fontsize=10)
fig.tight_layout(); fig.savefig('searches/TTS-0227/figures/fold_true_period.png', dpi=110)
