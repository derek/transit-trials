"""Per-sector Nyquist-limited period, refined 2P, odd/even minima per sector, out-of-eclipse flatness, plot."""
import json, numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from astropy.timeseries import LombScargle
from transit import data
L = data.load(92025383); g = data.good(L); t, f, s = L['t'][g], L['f'][g], L['s'][g]
res = {}
fig, ax = plt.subplots(1, 2, figsize=(11, 4))
for k, sec in enumerate(np.unique(s)):
    m = s == sec; tt = t[m]; ff = f[m] / np.nanmedian(f[m]) - 1
    cad = float(np.median(np.diff(tt)) * 1440); nyq = 0.5 / (cad / 1440)
    fr = np.linspace(0.5, nyq * 0.98, 100000); p = LombScargle(tt, ff, nterms=4).power(fr * 0 + fr) if False else LombScargle(tt, ff).power(fr)
    f1 = fr[np.argmax(p)]
    # refine 2P with a 6-harmonic model on a fine grid around f1/2
    best = None
    for nu in np.linspace(f1 / 2 * 0.999, f1 / 2 * 1.001, 801):
        ls = LombScargle(tt, ff, nterms=6); pw = ls.power(np.array([nu]))[0]
        if best is None or pw > best[1]: best = (nu, pw)
    P2 = 1 / best[0]
    ph = ((tt - tt[0]) / P2) % 1; nb = 60; b = (ph * nb).astype(int)
    y = np.array([np.nanmedian(ff[b == i]) for i in range(nb)]); e = np.array([1.2533 * np.nanstd(ff[b == i]) / np.sqrt((b == i).sum()) for i in range(nb)])
    i0 = np.argmin(y); y = np.roll(y, -i0); e = np.roll(e, -i0)
    d1, d2 = y[0], y[nb // 2 - 2:nb // 2 + 3].min(); j2 = nb // 2 - 2 + np.argmin(y[nb // 2 - 2:nb // 2 + 3])
    hi = y > y.max() - 0.15 * (y.max() - y.min())
    res[str(int(sec))] = dict(cadence_min=cad, nyquist_cd=nyq, P_main=float(1 / f1), P2=float(P2), primary_ppm=float(d1 * 1e6), secondary_ppm=float(d2 * 1e6),
        secondary_phase=float(j2 / nb), diff_sigma=float(abs(d1 - d2) / np.hypot(e[0], e[j2])), max_ppm=float(y.max() * 1e6),
        near_max_fraction=float(hi.mean()), n=int(m.sum()))
    ax[k].errorbar(np.arange(nb) / nb, y * 1e3, e * 1e3, fmt='o', ms=3); ax[k].set_title(f'Sector {int(sec)} ({cad:.0f}-min), folded at {P2:.5f} d')
    ax[k].set_xlabel('phase (deepest dip at 0)'); ax[k].set_ylabel('brightness change (parts per thousand)')
    print(sec, json.dumps(res[str(int(sec))]))
fig.tight_layout(); fig.savefig('fold_2P.png', dpi=110)
json.dump(res, open('data/fold_by_sector.json', 'w'), indent=1)
