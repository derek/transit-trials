"""Step 8: eye-check folds (one page per star) at the found period and twice it, from the same prepped data."""
import sys, os, numpy as np, pandas as pd, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, '/mnt/project-files/shared-data')
import lccache as lc, wdsearch as ws
smp = pd.read_csv('sdb_sample.csv').drop_duplicates('tic').set_index('tic')
for arg in sys.argv[1:]:
    tic, P = arg.split(':'); tic = int(tic); P = float(P)
    d = lc.lightcurve(tic, 'spoc2min', sectors=[int(x) for x in str(smp.loc[tic, 'sectors']).split(',')])
    T, Y = [], []
    for s in d.sectors:
        m = d['sector'] == s; r = ws.prep_sector(d['time'][m], d['pdcsap_flux'][m].astype(float), d['quality'][m])
        if r: T.append(r[0]); Y.append(r[1])
    t, y = np.concatenate(T), np.concatenate(Y)
    fig, ax = plt.subplots(1, 2, figsize=(11, 3.8))
    for a, p in zip(ax, (P, 2 * P)):
        ph = ((t - t[0]) / p) % 1; o = np.argsort(ph); nb = 100
        b = np.array([np.median(y[o][(ph[o] >= i / nb) & (ph[o] < (i + 1) / nb)]) for i in range(nb)])
        a.plot(ph, y * 100, ',', color='0.7'); a.plot((np.arange(nb) + .5) / nb, b * 100, 'k-')
        lo, hi = np.nanpercentile(b * 100, [0, 100]); a.set_ylim(lo - 3 * (hi - lo + .05), hi + 3 * (hi - lo + .05))
        a.set_title(f'P = {p:.6f} d'); a.set_xlabel('phase'); a.set_ylabel('flux change (%)')
    fig.suptitle(f'TIC {tic} {smp.loc[tic, "Name"]} ({smp.loc[tic, "SpClass"]}), {len(d.sectors)} sectors')
    fig.tight_layout(); fig.savefig(f'figs/fold_{tic}.png', dpi=90); plt.close(fig); print(tic, 'ok')
