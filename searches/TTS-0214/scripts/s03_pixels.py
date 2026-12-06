"""Is the eclipse on TIC 92025383? TESScut 15x15 per sector: per-pixel in-eclipse minus out-of-eclipse (both eclipses),
difference-image centroid vs the target's position and vs Gaia neighbours (G<19 within 3'). Measures only."""
import json, numpy as np, lccache as lc
from astropy.io import fits
from astropy.wcs import WCS
from transit import data
RA, DEC = 191.35420072537, 17.55323953039   # Gaia DR3 3935640543786786176
NB = [(191.33573618846, 17.52145257846, 'G 9.0 LPV 131"'), (191.36651559941, 17.52775628624, 'G 14.4 at 102"'),
      (191.35456438578, 17.54363349929, 'G 18.8 at 35"'), (191.33847944517, 17.54499965783, 'G 16.7 at 62"')]
FB = json.load(open('data/fold_by_sector.json'))
L = data.load(92025383); g = data.good(L); T, F, S = L['t'][g], L['f'][g], L['s'][g]
cuts = lc.tesscut(92025383, sectors=[23, 49], size=15, workers=2)
out = {}
for sec, p in sorted(cuts.items()):
    P = FB[str(int(sec))]['P2']; m = S == int(sec); tt, ff = T[m], F[m]
    ph = ((tt - tt[0]) / P) % 1; nb = 60; b = (ph * nb).astype(int); y = [np.nanmedian(ff[b == i]) for i in range(nb)]
    t0 = tt[0] + (np.argmin(y) + 0.5) / nb * P
    with fits.open(p) as h:
        d = h[1].data; w = WCS(h[2].header); t = np.asarray(d['TIME'], float); fl = np.asarray(d['FLUX'], float); q = np.asarray(d['QUALITY'])
    ok = (q == 0) & np.isfinite(t) & np.all(np.isfinite(fl.reshape(len(t), -1)), axis=1); t, fl = t[ok], fl[ok]
    # remove slow changes per pixel (the G 9 neighbour is a long-period variable): subtract a 0.75-day running median
    hp = np.empty_like(fl); half = 0.375
    for k in range(len(t)):
        sel = np.abs(t - t[k]) < half; hp[k] = fl[k] - np.median(fl[sel], axis=0)
    base = np.median(fl, axis=0); fl = hp + base
    pp = ((t - t0) / P + 0.25) % 1 - 0.25          # primary at 0, secondary at 0.5
    ine = (np.abs(pp) < 0.035) | (np.abs(pp - 0.5) < 0.035); oot = (np.abs(pp - 0.25) < 0.1) | (np.abs(pp + 0.25 - 1) < 0.1) | (np.abs(pp + 0.25) < 0.1)
    med_o = np.median(fl[oot], axis=0); diff = med_o - np.median(fl[ine], axis=0)
    err = 1.2533 * 1.4826 * np.median(np.abs(fl[oot] - med_o), axis=0) / np.sqrt(ine.sum())  # robust (MAD) noise
    x0, y0 = w.all_world2pix([[RA, DEC]], 0)[0]
    sig = diff / err; iy, ix = np.unravel_index(np.argmax(sig), sig.shape)
    yy, xx = np.mgrid[:diff.shape[0], :diff.shape[1]]; win = (abs(yy - iy) <= 1) & (abs(xx - ix) <= 1) & (diff > 0)
    cx = float((diff[win] * xx[win]).sum() / diff[win].sum()); cy = float((diff[win] * yy[win]).sum() / diff[win].sum())
    wm = (abs(yy - round(y0)) <= 1) & (abs(xx - round(x0)) <= 1)
    mx = float((med_o[wm] * xx[wm]).sum() / med_o[wm].sum()); my = float((med_o[wm] * yy[wm]).sum() / med_o[wm].sum())
    nbs = []
    for ra, dec, lab in NB:
        nx, ny = w.all_world2pix([[ra, dec]], 0)[0]; nbs.append(dict(label=lab, x=float(nx), y=float(ny), dist_from_diff_centroid_px=float(np.hypot(nx - cx, ny - cy))))
    frac = diff / med_o
    out[str(int(sec))] = dict(P=P, t0=float(t0), n_in=int(ine.sum()), n_out=int(oot.sum()), target_px=[float(x0), float(y0)],
        diff_peak_px=[int(ix), int(iy)], diff_centroid_px=[cx, cy], oot_light_centroid_px=[mx, my],
        offset_diff_vs_light_px=float(np.hypot(cx - mx, cy - my)), offset_diff_vs_target_px=float(np.hypot(cx - x0, cy - y0)),
        peak_sigma=float(diff[iy, ix] / err[iy, ix]), frac_depth_target_pixel_ppm=float(frac[int(round(y0)), int(round(x0))] * 1e6),
        frac_depth_3x3_ppm=float(diff[wm].sum() / med_o[wm].sum() * 1e6), neighbours=nbs,
        sig_map_top5=[[int(a), int(b_), float(sig[a, b_])] for a, b_ in zip(*np.unravel_index(np.argsort(sig, axis=None)[::-1][:5], sig.shape))],
        frac_depth_at_lpv_pixel_ppm=float(frac[int(round(nbs[0]['y'])), int(round(nbs[0]['x']))] * 1e6), sig_at_lpv_pixel=float(sig[int(round(nbs[0]['y'])), int(round(nbs[0]['x']))]))
    print(sec, json.dumps(out[str(int(sec))])[:900], flush=True)
    np.save(f'data/diffimage_s{int(sec)}.npy', np.stack([diff, err, med_o]))
json.dump(out, open('data/pixels.json', 'w'), indent=1)
