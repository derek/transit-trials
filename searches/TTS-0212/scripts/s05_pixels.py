"""Is the 1.017-day wave on TIC 194923900? TESScut 15x15 (sectors 91, 92). Each pixel's flux (after removing slow changes
with a 1.5-day running median) is fitted with the light-curve shape (6 harmonics at the sector's orbital period from s02,
QLP curve): the per-pixel amplitude map shows where the varying light comes from. Centroid of the amplitude map vs the
target's Gaia position and vs Gaia neighbours G<16 within 150". Measures only."""
import json, numpy as np, lccache as lc
from astropy.io import fits
from astropy.wcs import WCS
RA, DEC = 271.42589672948, -30.14927155972  # Gaia DR3 4050000537741625472
FB = json.load(open('data/fold_by_sector.json')); H = json.load(open('data/harmonics.json'))
NB = [l.split('\t') for l in open('data/gaia_neighbours_G16_150as.tsv').read().splitlines() if l.strip()]
NB = [(float(a[2]), float(a[3]), float(a[4]), float(a[0]), a[1]) for a in NB if float(a[0]) > 1]
t0, f0, s0 = np.load('data/lc.npy')
cuts = lc.tesscut(194923900, sectors=[91, 92], size=15, workers=2); print(cuts)
out = {}
for sec, p in sorted(cuts.items()):
    P = FB[str(int(sec))]['P_orb']; m = s0 == int(sec)
    w2 = 2 * np.pi * t0[m] / P
    X = np.column_stack([np.ones(m.sum())] + [g(k * w2) for k in range(1, 7) for g in (np.cos, np.sin)])
    c, *_ = np.linalg.lstsq(X, f0[m] / np.nanmedian(f0[m]) - 1, rcond=None)
    def shape(tt):
        w = 2 * np.pi * tt / P; Y = np.column_stack([np.zeros(len(tt))] + [g(k * w) for k in range(1, 7) for g in (np.cos, np.sin)]); return Y @ c
    with fits.open(p) as h:
        d = h[1].data; wcs = WCS(h[2].header); t = np.asarray(d['TIME'], float); fl = np.asarray(d['FLUX'], float); q = np.asarray(d['QUALITY'])
    ok = (q == 0) & np.isfinite(t) & np.all(np.isfinite(fl.reshape(len(t), -1)), axis=1); t, fl = t[ok], fl[ok]
    hp = np.empty_like(fl); half = 0.75
    for k in range(0, len(t)):
        sel = np.abs(t - t[k]) < half; hp[k] = fl[k] - np.median(fl[sel], axis=0)
    sh = shape(t); sh = sh - sh.mean()
    A = (hp * sh[:, None, None]).sum(0) / (sh ** 2).sum()      # e-/s per unit of relative change
    res = hp - A[None] * sh[:, None, None]; err = 1.4826 * np.median(np.abs(res - np.median(res, 0)), 0) / np.sqrt((sh ** 2).sum())
    sig = A / err; base = np.median(fl, 0)
    x0, y0 = wcs.all_world2pix([[RA, DEC]], 0)[0]
    iy, ix = np.unravel_index(np.argmax(A), A.shape); yy, xx = np.mgrid[:A.shape[0], :A.shape[1]]
    win = (abs(yy - iy) <= 1) & (abs(xx - ix) <= 1) & (A > 0)
    cx = float((A[win] * xx[win]).sum() / A[win].sum()); cy = float((A[win] * yy[win]).sum() / A[win].sum())
    nbs = []
    for ra, dec, g, r, sid in NB:
        nx, ny = wcs.all_world2pix([[ra, dec]], 0)[0]
        nbs.append(dict(source=sid, G=g, sep_arcsec=r, x=float(nx), y=float(ny), dist_from_amp_centroid_px=float(np.hypot(nx - cx, ny - cy))))
    nbs.sort(key=lambda z: z['dist_from_amp_centroid_px'])
    tx, ty = int(round(x0)), int(round(y0)); wm = (abs(yy - ty) <= 1) & (abs(xx - tx) <= 1)
    out[str(int(sec))] = dict(P=P, n=int(len(t)), target_px=[float(x0), float(y0)], amp_peak_px=[int(ix), int(iy)], amp_peak_sigma=float(sig[iy, ix]),
        amp_centroid_px=[cx, cy], offset_centroid_vs_target_px=float(np.hypot(cx - x0, cy - y0)),
        amp_target_pixel=float(A[ty, tx]), amp_target_pixel_sigma=float(sig[ty, tx]),
        rel_amp_target_pixel=float(A[ty, tx] / base[ty, tx]), rel_amp_3x3=float(A[wm].sum() / base[wm].sum()),
        top5=[[int(a), int(b), float(A[a, b]), float(sig[a, b])] for a, b in zip(*np.unravel_index(np.argsort(A, axis=None)[::-1][:5], A.shape))],
        nearest_neighbours_to_centroid=nbs[:5])
    print(sec, json.dumps(out[str(int(sec))])[:1500], flush=True)
    np.save(f'data/ampmap_s{int(sec)}.npy', np.stack([A, err, base]))
json.dump(out, open('data/pixels.json', 'w'), indent=1)
