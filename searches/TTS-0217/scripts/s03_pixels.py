"""Where do the eclipses and the wave come from? TESScut 15x15, sectors 61 and 88 (200-s). Each pixel's flux, after
removing slow changes (2-day running median) and the per-cadence median of the cutout (background errors), is fitted at once with two shapes taken from the QLP light curve of the
same sector: (1) the eclipse shape (QLP folded at 7.0608 d, wave removed), (2) the wave (harmonics 3-6 of 1.6946 d,
eclipses masked; s02). The per-pixel amplitude map of each shape shows where that varying light comes from;
centroids (3x3 around the peak) vs the target's Gaia position and the Gaia neighbours (G<17 within 150").
Approach copied from searches/TTS-0212/scripts/s05_pixels.py. Measures only."""
import json, numpy as np, lccache as lc
from astropy.io import fits
from astropy.wcs import WCS
RA, DEC = 113.82885862073604, -25.727152710310268   # Gaia DR3 5614869299362677632
A = json.load(open('data/lc_analysis.json')); W = json.load(open('data/wave.json'))
P, T0, phs = A['P_ecl'], A['T0'], A['secondary_phase']; P4 = 4 * W['P_w']
NB = [l.split('\t') for l in open('data/gaia_neighbours_raw.tsv').read().splitlines() if l.strip() and not l.startswith('#')][3:]
NB = [(float(a[2]), float(a[3]), float(a[4]), float(a[0]), a[1]) for a in NB if a[0].strip() and float(a[0]) > 1]
t0, f0, s0 = np.load('data/lc.npy')
def wave_design(tt): w = 2 * np.pi * tt / P4; return np.column_stack([g(k * w) for k in range(3, 7) for g in (np.cos, np.sin)])
out = {}
cuts = lc.tesscut(110107016, sectors=[61, 88], size=15, workers=2); print(cuts, flush=True)
for sec, path in sorted(cuts.items()):
    m = s0 == int(sec); tt, ff = t0[m], f0[m]
    pp = ((tt - T0) / P + 0.25) % 1 - 0.25; ecl = (np.abs(pp) < 0.02) | (np.abs(pp - phs) < 0.02)
    cw, *_ = np.linalg.lstsq(np.column_stack([np.ones((~ecl).sum()), wave_design(tt[~ecl])]), ff[~ecl], rcond=None)
    wave = lambda x: wave_design(x) @ cw[1:]
    # eclipse shape: fold residual (wave removed) on a fine grid, interpolate
    r = ff - wave(tt); nb = 700; ph = ((tt - T0) / P) % 1; b = (ph * nb).astype(int)
    y = np.array([np.median(r[b == i]) if (b == i).sum() > 2 else 0.0 for i in range(nb)]); y = y - np.median(y)
    xg = (np.arange(nb) + 0.5) / nb; outside = np.ones(nb, bool)
    for c in (0, phs): outside &= np.abs(((xg - c + 0.5) % 1) - 0.5) > 0.02
    y[outside] = 0.0
    eclm = lambda x: np.interp(((x - T0) / P) % 1, np.r_[xg - 1, xg, xg + 1], np.r_[y, y, y])
    with fits.open(path) as h:
        d = h[1].data; wcs = WCS(h[2].header); t = np.asarray(d['TIME'], float); fl = np.asarray(d['FLUX'], float); q = np.asarray(d['QUALITY'])
    ok = (q == 0) & np.isfinite(t) & np.all(np.isfinite(fl.reshape(len(t), -1)), axis=1); t, fl = t[ok], fl[ok]
    hp = np.empty_like(fl)
    for k in range(len(t)):
        sel = np.abs(t - t[k]) < 1.0; hp[k] = fl[k] - np.median(fl[sel], axis=0)
    # TESScut FLUX is background-subtracted; errors in that background are the same in every pixel and showed up as a
    # uniform +-30-80 sigma offset across the whole map in a first try. Remove the per-cadence median over the cutout.
    hp = hp - np.median(hp.reshape(len(t), -1), axis=1)[:, None, None]
    X = np.column_stack([np.ones(len(t)), eclm(t), wave(t)]); X[:, 1:] -= X[:, 1:].mean(0)
    Y = hp.reshape(len(t), -1); c, *_ = np.linalg.lstsq(X, Y, rcond=None)
    res = Y - X @ c; sd = 1.4826 * np.median(np.abs(res - np.median(res, 0)), 0)
    cov = np.linalg.inv(X.T @ X); err = sd[None] * np.sqrt(np.diag(cov))[:, None]
    shp = fl.shape[1:]; base = np.median(fl, 0)
    x0, y0 = wcs.all_world2pix([[RA, DEC]], 0)[0]; yy, xx = np.mgrid[:shp[0], :shp[1]]
    tx, ty = int(round(x0)), int(round(y0)); wm = (abs(yy - ty) <= 1) & (abs(xx - tx) <= 1)
    o = dict(n=int(len(t)), target_px=[float(x0), float(y0)], n_eclipse_points=int((np.abs(eclm(t)) > 0).sum()))
    for j, lab in ((1, 'eclipse'), (2, 'wave')):
        Am = c[j].reshape(shp); Em = err[j].reshape(shp); sig = Am / Em   # positive = pixel varies like the QLP shape
        iy, ix = np.unravel_index(np.argmax(sig), shp)
        win = (abs(yy - iy) <= 1) & (abs(xx - ix) <= 1) & (Am > 0)
        cx = float((Am[win] * xx[win]).sum() / Am[win].sum()); cy = float((Am[win] * yy[win]).sum() / Am[win].sum())
        nbs = []
        for ra, dec, g, rr, sid in NB:
            nx, ny = wcs.all_world2pix([[ra, dec]], 0)[0]
            nbs.append(dict(source=sid, G=g, sep_arcsec=rr, x=float(nx), y=float(ny), dist_px=float(np.hypot(nx - cx, ny - cy))))
        nbs.sort(key=lambda z: z['dist_px'])
        o[lab] = dict(peak_px=[int(ix), int(iy)], peak_sigma=float(sig[iy, ix]), centroid_px=[cx, cy],
                      offset_vs_target_px=float(np.hypot(cx - x0, cy - y0)), offset_vs_target_arcsec=float(21 * np.hypot(cx - x0, cy - y0)),
                      target_pixel_sigma=float(sig[ty, tx]), rel_amp_3x3=float(Am[wm].sum() / base[wm].sum()),
                      top5=[[int(a), int(b_), round(float(sig[a, b_]), 1)] for a, b_ in zip(*np.unravel_index(np.argsort(sig, axis=None)[::-1][:5], shp))],
                      nearest_neighbours_to_centroid=nbs[:4])
        np.save(f'data/{lab}_map_s{int(sec)}.npy', np.stack([Am, Em, base]))
    out[str(int(sec))] = o; print(sec, json.dumps(o)[:2500], flush=True)
json.dump(out, open('data/pixels.json', 'w'), indent=1)
