"""Figure: the first two days of sector 78 for TIC 233683153 (brightness, background, star position), hourly bins.
   python3 searches/TTS-0131/scripts/s04_figure.py   -> figures/sector78_start.png"""
import os
import numpy as np, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
from transit import data
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
L = data.load(233683153, sectors=[78]); t, g = L['t'], data.good(L)
w = g & (t < 3437)
fig, ax = plt.subplots(3, 1, figsize=(8, 7), sharex=True)
for a, y, lab in ((ax[0], L['f'], 'brightness (1 = normal)'), (ax[1], L['b'], 'background sky (e-/s)'),
                  (ax[2], L['c2'], 'star position, row (pixels)')):
    a.plot(t[w], y[w], '.', ms=2, color='0.6')
    bins = np.arange(t[w].min(), 3437, 1 / 24); idx = np.digitize(t[w], bins)
    a.plot([t[w][idx == i].mean() for i in np.unique(idx)], [np.nanmedian(y[w][idx == i]) for i in np.unique(idx)], 'k-')
    a.set_ylabel(lab)
for a in ax:
    a.axvspan(t.min(), t[g].min(), color='orange', alpha=0.3)
    a.axvline(3434.61, color='r', ls='--')
ax[0].set_ylim(0.95, 1.08)
ax[0].set_title('TIC 233683153, start of TESS sector 78: orange = flagged for scattered light, red = the "dip"')
ax[2].set_xlabel('time (BTJD days)')
os.makedirs(os.path.join(HERE, 'figures'), exist_ok=True)
fig.tight_layout(); fig.savefig(os.path.join(HERE, 'figures', 'sector78_start.png'), dpi=110)
