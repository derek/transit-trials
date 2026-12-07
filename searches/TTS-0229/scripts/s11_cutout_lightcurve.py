"""Simple light curve from TESS image cut-outs, for sectors that have images but no TESS-SPOC or QLP light curve.
Same building blocks as DIPLO's empty-sky control (transit.skyctl: background = median of the faintest quarter of pixels,
soft circular aperture on the target), aperture radius 2 pixels, empty edge-of-chip pixels left out, then a 2-day running median to take out slow trends.
Checked on sector 36, where the TESS-SPOC light curve shows the dip.
   python s11_cutout_lightcurve.py TIC out.npz"""
import sys, numpy as np
from astropy.io import fits
from transit import data, skyctl
tic = int(sys.argv[1])
cut = data.lc.tesscut(tic, size=15)
out = {}
for s, path in sorted(cut.items(), key=lambda kv: int(kv[0])):
    try:
        with fits.open(path) as h:
            d = h[1].data; t = np.asarray(d['TIME'], float); fl = np.asarray(d['FLUX'], float); q = np.asarray(d['QUALITY'])
    except Exception as e:
        print(s, 'unreadable', e); continue
    # a star close to the edge of the camera chip has empty (NaN) columns in its cut-out: leave those pixels out
    live = np.isfinite(fl).mean(axis=0) > 0.9
    ok = (q == 0) & np.isfinite(t) & np.all(np.isfinite(fl[:, live]), axis=1)
    t, fl = t[ok], fl[ok]
    if len(t) < 100:
        print(s, 'too few good images', len(t)); continue
    flat = fl[:, live]
    bkg = np.median(np.sort(flat, axis=1)[:, :max(1, flat.shape[1] // 4)], axis=1)
    sub = np.where(live, fl - bkg[:, None, None], 0.0)
    w = skyctl.soft_circle(sub.shape[1:], (sub.shape[2] - 1) / 2, (sub.shape[1] - 1) / 2, 2.0)
    if (w * ~live).sum() > 0:
        print(s, 'aperture touches the chip edge'); continue
    f = (sub * w).sum(axis=(1, 2)); f = f / np.median(f)
    med = np.array([np.median(f[np.abs(t - x) < 1.0]) for x in t])
    out[f't{int(s)}'] = t; out[f'f{int(s)}'] = f / med; out[f'raw{int(s)}'] = f; out[f'bkg{int(s)}'] = bkg
    d = np.diff(f / med); print(int(s), len(t), round(t.min(), 2), round(t.max(), 2), 'scatter ppt', round(1.4826 * np.median(np.abs(d - np.median(d))) / 2 ** .5 * 1e3, 2), flush=True)
np.savez(sys.argv[2], **out)
