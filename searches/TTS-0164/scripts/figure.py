"""Folded transit of Ember under three cleanings of NASA's PDCSAP flux, with each fit's model. Writes recheck.png."""
import json, os
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import batman

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'data')   # outputs go to ../data
R = json.load(open(os.path.join(OUT, 'results.json')))
names = dict(local='NASA flux, straight line per transit', gp='NASA flux, Gaussian-process cleaning', diplo="NASA flux, DIPLO 0.5.0's cleaning")
fig, axs = plt.subplots(1, 3, figsize=(13, 4.2), sharey=True)
for ax, lab in zip(axs, ['local', 'gp', 'diplo']):
    z = np.load(os.path.join(OUT, f'lc_{lab}_near_transit.npz'))
    F = R['fits'][lab]
    P, t0, k, b, rho = F['P'][0], F['t0'][0], F['k'][0], F['b'][0], F['rho_cgs'][0]
    x = ((((z['t'] - t0) / P + 0.5) % 1 - 0.5) * P) * 24
    bins = np.arange(-4.8, 4.81, 0.25)
    i = np.digitize(x, bins)
    bx = np.array([x[i == j].mean() for j in range(1, len(bins)) if (i == j).sum() > 3])
    by = np.array([z['f'][i == j].mean() for j in range(1, len(bins)) if (i == j).sum() > 3])
    be = np.array([z['f'][i == j].std() / np.sqrt((i == j).sum()) for j in range(1, len(bins)) if (i == j).sum() > 3])
    ax.plot(x, z['f'], '.', ms=1, color='0.8', zorder=0)
    ax.errorbar(bx, by, be, fmt='o', ms=3.5, color='k', zorder=2)
    a = (6.674e-8 * rho * (P * 86400) ** 2 / (3 * np.pi)) ** (1 / 3)
    p = batman.TransitParams(); p.t0 = 0; p.per = P; p.rp = k; p.a = a; p.inc = np.degrees(np.arccos(b / a)); p.ecc = 0; p.w = 90
    p.u = [0.3, 0.3]; p.limb_dark = 'quadratic'
    tt = np.linspace(-0.2, 0.2, 800)
    ax.plot(tt * 24, batman.TransitModel(p, tt).light_curve(p), color='C3', lw=1.5, zorder=3)
    ax.set_title(f"{names[lab]}\ndepth {100 * F['depth_k2'][0]:.2f}% (+{100 * (F['depth_k2'][2] - F['depth_k2'][0]):.2f}/-{100 * (F['depth_k2'][0] - F['depth_k2'][1]):.2f}), {F['T14_h'][0]:.2f} h", fontsize=9.5)
    ax.set_xlabel('hours from mid-transit'); ax.set_xlim(-4.8, 4.8); ax.set_ylim(0.955, 1.03)
axs[0].set_ylabel('relative brightness')
fig.suptitle('Ember (TIC 38699429): the same 11.718-day dip under three different cleanings of NASA\'s light curve (31 sectors, 2018-2023)', fontsize=10.5)
fig.tight_layout()
fig.savefig(os.path.join(OUT, '..', 'figures', 'recheck.png'), dpi=110)
print('ok')
