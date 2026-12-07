"""figure.png: TESS (QLP) light curve folded on our 3.01534 d ephemeris (grey, binned black) with every Gaia DR4 G epoch
(red = within the dip window, blue = outside) on the same ephemeris. Gaia flux scaled to its own median."""
import sys, json, numpy as np, pandas as pd, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
sys.path.insert(0, '/home/user/transit-trials/tools'); import hunt_kit as hk
from transit import periodic, data
T = json.load(open('data/tess_ephemeris.json')); E = pd.read_csv('data/gaia_epochs_phased.csv')
L, src = hk.load(99146025); t, f, sd, info = periodic.prep(L, invert=False, star=data.star(99146025, gaia=False))
n = np.round((t - T['T0_btjd'])/T['P']); dt = (t - T['T0_btjd'] - n*T['P'])*24
fig, ax = plt.subplots(figsize=(8, 4.5)); w = np.abs(dt) < 8
ax.plot(dt[w], (f[w]-1)*1e3, '.', color='0.75', ms=2, label='TESS (MIT QLP), 24 dips')
b = np.linspace(-8, 8, 81); i = np.digitize(dt[w], b); m = [np.median((f[w][i == k]-1)*1e3) if (i == k).sum() > 3 else np.nan for k in range(1, len(b))]
ax.plot(0.5*(b[1:]+b[:-1]), m, 'k-', lw=1.5, label='TESS, binned')
g = E[np.abs(E.dt_tess_h) < 8]
ax.plot(g.dt_tess_h[~g.tess_in], -g.drop_ppt[~g.tess_in], 'o', color='tab:blue', ms=5, label='Gaia DR4, outside the dip window')
ax.plot(g.dt_tess_h[g.tess_in], -g.drop_ppt[g.tess_in], 'o', color='tab:red', ms=7, label='Gaia DR4, inside (2014-2019)')
ax.set_xlabel('hours from predicted mid-dip (TESS period 3.01534 d)'); ax.set_ylabel('brightness change (parts per thousand)')
ax.set_title('TIC 99146025 (Gaia-TROI-01004): Gaia\'s dips land on the TESS 3.015-day rhythm'); ax.legend(fontsize=8, loc='lower left')
fig.tight_layout(); fig.savefig('figure.png', dpi=110); print('ok', len(g))
