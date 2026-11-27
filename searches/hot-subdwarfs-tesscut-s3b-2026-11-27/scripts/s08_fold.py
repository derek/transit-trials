"""Step 8: phase-folded TESScut light curves (s02_tesscut.py) (same prep as the search) for stars above the own null, by hand vetting.
Usage: s08_fold.py TIC:P [TIC:P ...]"""
import sys, os, numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import s03_search as S, wdsearch as ws
for arg in sys.argv[1:]:
    tic, P = int(arg.split(':')[0]), float(arg.split(':')[1])
    z_ = np.load(os.path.join(S.LCDIR, f'{tic}.npz')); t, q, sec, f = z_['time'], z_['quality'], z_['sector'], z_['flux'].astype(float)
    class _D(dict): pass
    d = _D(); d.sectors = sorted(int(s_) for s_ in np.unique(sec) if np.nanmedian(f[sec == s_]) > 0)
    fig, ax = plt.subplots(1, 3, figsize=(15, 4)); T, Y, SS = [], [], []
    for s in d.sectors:
        m = sec == s; r = ws.prep_sector(t[m], f[m], q[m])
        if r is None: continue
        T.append(r[0]); Y.append(r[1]); SS.append(np.full(len(r[0]), s))
    T, Y, SS = map(np.concatenate, (T, Y, SS))
    for j, PP in enumerate((P, 2 * P)):
        ph = ((T - T[0]) / PP) % 1; o = np.argsort(ph); nb = 100
        b = np.array([np.nanmedian(Y[o][(ph[o] >= i / nb) & (ph[o] < (i + 1) / nb)]) for i in range(nb)])
        ax[j].plot(ph, Y, ',', alpha=.3, color='0.5'); ax[j].plot((np.arange(nb) + .5) / nb, b, 'r.-')
        ax[j].set_ylim(np.nanpercentile(b, 0) - 3 * np.nanstd(b) - 0.002, np.nanpercentile(b, 100) + 3 * np.nanstd(b) + 0.002)
        ax[j].set_title(f'TIC {tic} P={PP:.5f} d'); ax[j].set_xlabel('phase')
    for s in np.unique(SS):
        m = SS == s; ph = ((T[m] - T[0]) / P) % 1; nb = 50
        b = [np.nanmedian(Y[m][(ph >= i / nb) & (ph < (i + 1) / nb)]) for i in range(nb)]
        ax[2].plot((np.arange(nb) + .5) / nb, b, '.-', label=f'S{s}')
    ax[2].legend(fontsize=7); ax[2].set_title('per sector')
    fig.tight_layout(); fig.savefig(f'figures/fold_{tic}.png', dpi=70); plt.close(fig)
    # depth + odd/even at P
    ph = (((T - T[0]) / P) + 0) % 1
    print(tic, P, 'binned min', round(float(np.nanmin(b)), 4))
