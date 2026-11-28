"""Case figures for the two leads: the light curve folded at the TESS period (around the dip, and around
half-way between dips where a second eclipse would be).  python3 scripts/s09_figures.py"""
import sys, os, json
sys.path.insert(0, '/home/user/transit-trial/tools'); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
from transit import data, periodic
import qlp
SPOC = data.load
for tic, run, label in ((93622019, 'qlp', 'QLP light curves, 760 days'), (445886244, 'tesscut', 'our photometry from TESS image cutouts, 4 sectors')):
    V = json.load(open(f'data/deep_info/{tic}.json'))['V']
    if run == 'qlp':
        L = qlp.load_qlp(tic)
    else:
        z = np.load(f'data/run_tesscut/lc_{tic}.npz'); L = {k: z[k] for k in z.files}
    st = data.star(tic, gaia=False)
    t, f, sd, _ = periodic.prep(L, star=st, mask=(V['P'], V['t0'], V['dur_h'] / 24))
    P, t0 = V['P'], V['t0']
    ph = ((t - t0) / P + 0.5) % 1 - 0.5
    fig, ax = plt.subplots(1, 2, figsize=(10, 3.6), sharey=True)
    for a, c, title in ((ax[0], 0.0, 'Around the dip'), (ax[1], 0.5, 'Half-way between dips (a second eclipse would show here)')):
        x = (((ph - c) + 0.5) % 1 - 0.5) * P * 24
        m = np.abs(x) < 4 * V['dur_h']
        a.plot(x[m], (f[m] - 1) * 1e3, '.', ms=1.5, color='0.65', rasterized=True)
        bins = np.linspace(-4 * V['dur_h'], 4 * V['dur_h'], 49)
        idx = np.digitize(x[m], bins)
        bx = [x[m][idx == i].mean() for i in range(1, len(bins)) if (idx == i).sum() > 5]
        by = [np.median(f[m][idx == i] - 1) * 1e3 for i in range(1, len(bins)) if (idx == i).sum() > 5]
        a.plot(bx, by, 'o', ms=4, color='C0')
        a.set_title(title, fontsize=10); a.set_xlabel('Hours from the middle')
    ax[0].set_ylabel('Brightness change (parts per thousand)')
    lim = max(3 * V['depth_ppm'] / 1e3 * 0.6, 4 * sd * 1e3)
    ax[0].set_ylim(-1.6 * V['depth_ppm'] / 1e3, lim)
    fig.suptitle(f'TIC {tic}: folded every {P:.4f} days ({label})', fontsize=11)
    fig.tight_layout()
    fig.savefig(f'../../cases/TIC{tic}/figures/fold.png', dpi=110); plt.close(fig)
    print(tic, 'ok')
