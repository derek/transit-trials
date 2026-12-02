"""Sector 74 has TESS full-frame images of TIC 138588540 but no SPOC/TESS-SPOC light curve. Make a simple light curve
from the TESScut cut-out (lccache): sum a 3x3 aperture on the target, subtract the median of the cut-out's faintest
pixels as background, drop flagged frames. Run from the repository root.

RESULT (2 Dec 2026): not measured. The cut-out's lower-left corner is CCD column 7 (header 1CRV4P = 7) and the
target lands at cut-out pixel (7.4, 7.3), i.e. about CCD column 14: inside the detector's non-sky collateral
columns (science pixels start at column 45). The cut-out's median image is zero everywhere, so the 3x3 sum below is
noise, not starlight. The script now writes only this verdict (timing/data/s74_unmeasured.json)."""
import json, numpy as np, lccache as lc
from astropy.io import fits
from astropy.wcs import WCS
TIC = 138588540
info = lc.tic_info(TIC); tgt = (float(info['ra']), float(info['dec']))
paths = lc.tesscut(TIC, sectors=[74], size=15)
f = fits.open(paths[74]); d = f[1].data
t, F, q = d['TIME'], d['FLUX'], d['QUALITY']
w = WCS(f[2].header); x0, y0 = [int(round(float(v))) for v in w.all_world2pix(*tgt, 0)]
ok = np.isfinite(t) & np.all(np.isfinite(F), axis=(1, 2)) & (q == 0)
cube = F[ok]
bg = np.array([np.median(np.sort(im.ravel())[:60]) for im in cube])
ap = (cube[:, y0 - 1:y0 + 2, x0 - 1:x0 + 2] - bg[:, None, None]).sum(axis=(1, 2))
out = dict(t=t[ok].tolist(), f=(ap / np.median(ap)).tolist(), sector=74, aperture='3x3 at target, background = median of 60 faintest pixels',
           source='MAST TESScut via lccache', n=int(ok.sum()), n_flagged=int((~ok).sum()))
med = np.nanmedian(F, axis=0)
verdict = dict(sector=74, result='not measured', reason='target falls on collateral (non-sky) columns of the CCD; median cut-out image is zero',
               corner_ccd_column=int(f[1].header['1CRV4P']), target_cutout_pixel=[x0, y0], median_image_max=float(np.nanmax(np.abs(med))))
json.dump(verdict, open('searches/TTS-0138/timing/data/s74_unmeasured.json', 'w'), indent=1)
print('frames', out['n'], 'flagged', out['n_flagged'], 'range', t[ok].min(), t[ok].max(), 'scatter ppm', np.std(np.diff(out['f']))/np.sqrt(2)*1e6)
