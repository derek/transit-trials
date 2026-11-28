# Summary figure for one TOI: (1) folded dip, binned; (2) half an orbit later (secondary); (3) pixel host fit:
# chi-square penalty of every Gaia star as the dip's source vs separation. usage: s_fig.py <TIC>
import sys, numpy as np, pandas as pd, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from common import *
tic = int(sys.argv[1]); tg = target(tic); P, T0, D = tg['P'], tg['T0'], tg['dur_h'] / 24
src = 'tess-spoc' if detrended(tic, 'tess-spoc') is not None else 'qlp'; z = detrended(tic, src)
fig, ax = plt.subplots(1, 3, figsize=(13, 3.8))
def binned(x, f, w, nb=60):
    e = np.linspace(-w, w, nb + 1); i = np.digitize(x, e) - 1; c = 0.5 * (e[1:] + e[:-1])
    m = np.array([np.mean(f[i == k]) if np.sum(i == k) > 5 else np.nan for k in range(nb)])
    s = np.array([np.std(f[i == k]) / np.sqrt(np.sum(i == k)) if np.sum(i == k) > 5 else np.nan for k in range(nb)]); return c, m, s
W = max(3 * D, 0.3)
for a, off, ttl in [(ax[0], 0.0, 'The dip (folded, %s)' % src.upper()), (ax[1], 0.5 * P, 'Half an orbit later')]:
    x = phase(z['t'], P, T0 + off); m = np.abs(x) < W
    c, mm, ss = binned(x[m] * 24, (z['f'][m] - 1) * 1e6, W * 24)
    a.errorbar(c, mm, ss, fmt='o', ms=3, color='k'); a.axhline(0, color='0.6', lw=0.8); a.set_xlabel('hours from mid-dip'); a.set_ylabel('ppm'); a.set_title(ttl, fontsize=10)
lim = ax[0].get_ylim(); ax[1].set_ylim(lim)
h = pd.read_csv(os.path.join(wdir(tic), 'hostfit3_none.csv'), dtype={'source_id': str}); st = load(tic, 'star.json'); tid = str(int(st['inputs']['gaia_dr3']))
it = h.source_id == tid
ax[2].scatter(h.sep[~it], np.clip(h.dchi2_vs_best[~it], 0.1, None), s=np.clip(60 - 3 * h.dG[~it] ** 1.5, 4, 60), c='tab:blue', label='other Gaia stars')
ax[2].scatter(h.sep[it], np.clip(h.dchi2_vs_best[it], 0.1, None), s=90, marker='*', c='tab:red', label='target')
ax[2].axhline(9, color='0.5', ls='--', lw=0.8); ax[2].set_yscale('log'); ax[2].set_xlabel('distance from target (arcsec)'); ax[2].set_ylabel('fit penalty Δχ² (lower = better source)')
ax[2].set_title('Which star dims? (pixel fit)', fontsize=10); ax[2].legend(fontsize=8)
fig.suptitle(f"TOI-{tg['toi']:.2f} (TIC {tic})", fontsize=11); fig.tight_layout()
os.makedirs(os.path.join(wdir(tic), 'figures'), exist_ok=True); fig.savefig(os.path.join(wdir(tic), 'figures', f'TIC{tic}_summary.png'), dpi=110); print('ok', tic)
