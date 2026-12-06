"""Fold per sector at the orbital period Porb = 2 x strongest LS period (refined with a 6-harmonic model) and at 2 x Porb.
Compare the two minima (and two maxima) half a cycle apart; plot. Errors: 1.2533*std/sqrt(n) per bin, after a 5-sigma clip."""
import json, sys, numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from astropy.timeseries import LombScargle
t, f, s = np.load('data/lc.npy')
res = {}
secs = [int(x) for x in np.unique(s)]
fig, ax = plt.subplots(2, len(secs), figsize=(5 * len(secs), 7.5))
def fold(tt, ff, P, nb):
    ph = ((tt - tt[0]) / P) % 1; b = (ph * nb).astype(int)
    y = np.array([np.nanmedian(ff[b == i]) for i in range(nb)])
    e = np.array([1.2533 * np.nanstd(ff[b == i]) / np.sqrt(max((b == i).sum(), 1)) for i in range(nb)])
    i0 = np.argmin(y); return np.roll(y, -i0), np.roll(e, -i0)
def halves(y, e):
    nb = len(y); h = nb // 2; w = max(2, nb // 30)
    d1 = y[0]; j2 = h - w + np.argmin(y[h - w:h + w + 1]); d2 = y[j2]
    m1 = np.argmax(y[:h]); m2 = h + np.argmax(y[h:])
    return dict(min_ppm=[float(d1 * 1e6), float(d2 * 1e6)], second_min_phase=float(j2 / nb),
                min_diff_sigma=float(abs(d1 - d2) / np.hypot(e[0], e[j2])),
                max_ppm=[float(y[m1] * 1e6), float(y[m2] * 1e6)], max_diff_sigma=float(abs(y[m1] - y[m2]) / np.hypot(e[m1], e[m2])),
                peak_to_peak_ppm=float((y.max() - y.min()) * 1e6))
for k, sec in enumerate(secs):
    m = s == sec; tt = t[m]; ff = f[m] / np.nanmedian(f[m]) - 1
    r = ff - np.nanmedian(ff); mad = 1.4826 * np.nanmedian(np.abs(r))
    cad = float(np.median(np.diff(tt)) * 1440); nyq = 0.5 / (cad / 1440)
    fr = np.linspace(0.2, min(nyq * 0.98, 24), 100000); p = LombScargle(tt, ff).power(fr); f1 = fr[np.argmax(p)]
    best = None
    for nu in np.linspace(f1 / 2 * 0.995, f1 / 2 * 1.005, 801):
        pw = LombScargle(tt, ff, nterms=6).power(np.array([nu]))[0]
        if best is None or pw > best[1]: best = (nu, pw)
    Porb = 1 / best[0]
    # clip using the 6-harmonic model residuals
    mod = LombScargle(tt, ff, nterms=6).model(tt, best[0]); rr = ff - mod; sd = 1.4826 * np.median(np.abs(rr - np.median(rr)))
    keep = np.abs(rr - np.median(rr)) < 5 * sd; tt, ff = tt[keep], ff[keep]
    out = dict(cadence_min=cad, n=int(keep.sum()), n_clipped=int((~keep).sum()), P_ls=float(1 / f1), P_orb=float(Porb),
               model_resid_rms_ppm=float(sd * 1e6))
    for lab, P, nb, row in (('fold_P_orb', Porb, 60, 0), ('fold_2P_orb', 2 * Porb, 120, 1)):
        y, e = fold(tt, ff, P, nb); out[lab] = halves(y, e)
        a = ax[row, k] if len(secs) > 1 else ax[row]
        a.errorbar(np.arange(nb) / nb, y * 100, e * 100, fmt='o', ms=2.5); a.set_title(f'Sector {sec} ({cad:.0f}-min), folded at {P:.5f} d', fontsize=9)
        a.set_xlabel('phase (deepest dip at 0)'); a.set_ylabel('brightness change (%)')
    res[str(sec)] = out; print(sec, json.dumps(out))
fig.tight_layout(); fig.savefig('data/fold.png', dpi=100)
json.dump(res, open('data/fold_by_sector.json', 'w'), indent=1)
