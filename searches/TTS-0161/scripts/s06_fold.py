import sys, numpy as np, pandas as pd, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from transit import data, periodic
tics = [(28123069, 2.158584, 2011.446193), (193712550, 3.014640, 1684.294668), (235679023, 2.177605, 1683.471044)]
fig, ax = plt.subplots(len(tics), 1, figsize=(8, 9))
for a, (tic, P, t0) in zip(ax, tics):
    for inv, c in ((False, 'k'),):
        L = data.load(tic); st = data.star(tic, gaia=False)
        t, f, sd, info = periodic.prep(L, star=st)
        ph = ((t - t0) / P + 0.5) % 1 - 0.5
        bins = np.linspace(-0.5, 0.5, 101); idx = np.digitize(ph, bins)
        med = np.array([np.median(f[idx == i]) if (idx == i).sum() > 5 else np.nan for i in range(1, 101)])
        a.plot(ph, (f - 1) * 1e6, ',', color='0.75'); a.plot(0.5 * (bins[1:] + bins[:-1]), (med - 1) * 1e6, 'r-')
        a.set_ylim(np.nanmin((med - 1) * 1e6) - 300, np.nanmax((med - 1) * 1e6) + 300)
        a.set_title(f'TIC {tic} folded at Gaia DR4 period {P} d (n={len(t)}, sectors {info.get("sectors", "")})', fontsize=8)
        np.savetxt(f'fold_{tic}.txt', np.c_[0.5 * (bins[1:] + bins[:-1]), (med - 1) * 1e6], fmt='%.5f')
        print(tic, 'binned ppm min/max', np.nanmin((med - 1) * 1e6), np.nanmax((med - 1) * 1e6), 'sectors', info.get('sectors'))
a.set_xlabel('orbital phase')
plt.tight_layout(); plt.savefig('folds.png', dpi=110)
