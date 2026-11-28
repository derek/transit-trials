"""Step 12: TIC 306247349, which pixel the dips come from. For each sector 37-100: per-pixel light curves from the
15x15 TESScut cutout (background as in s02), each pixel divided by a 6-h running median; mean in-eclipse minus
out-of-eclipse (both eclipses, |phase| < 5 min of P = 0.1430839 d, t0 = 2307.37309) gives a difference image in
electrons/s. Total flux lost in each eclipse (7x7 px) is compared with the target star's expected TESS count rate. The dip source sits at the brightest pixel of the difference image; compared with the target pixel
(cutout centre) and the out-of-eclipse image. Also writes figures/tic306247349_pixels.png."""
import sys, glob, numpy as np
from astropy.io import fits
from scipy.ndimage import median_filter
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
P, T0, TIC = 0.1430839, 2307.37309, 306247349
files = sorted(glob.glob(f'/root/.cache/lccache/tesscut/*/tic{TIC}/s*_15x15.fits'))
fig, axs = plt.subplots(2, 6, figsize=(16, 5.6)); k = 0
for fn in files:
    with fits.open(fn) as h:
        s = h[0].header['SECTOR']; d = h[1].data
        from astropy.wcs import WCS as _W; _x, _y = _W(h[2].header).all_world2pix(166.750901, -54.325166, 0)
        t = d['TIME']; fl = d['FLUX'].astype(float); q = d['QUALITY']
    if s == 36: continue
    g = (q == 0) & np.isfinite(t) & np.all(np.isfinite(fl.reshape(len(t), -1)), axis=1); t, fl = t[g], fl[g]
    n = fl.shape[1]; c = n // 2; yy, xx = np.mgrid[:n, :n]
    med = np.nanmedian(fl, axis=0); far = np.hypot(yy - c, xx - c) > 4
    bk = np.nanmedian(fl[:, far & (med <= np.nanmedian(med[far]))], axis=1)
    fl = fl - bk[:, None, None]
    cad = np.median(np.diff(t)); kk = int(round(0.25 / cad)) | 1
    tr = median_filter(fl, size=(kk, 1, 1), mode='nearest')
    dph = ((t - T0) / P + 0.5) % 1 - 0.5
    ine = np.abs(dph * P) < 5 / 1440; oot = (np.abs(dph * P) > 15 / 1440) & (np.abs(dph * P) < 40 / 1440)
    diff = np.nanmean((tr - fl)[ine], axis=0) - np.nanmean((tr - fl)[oot], axis=0)   # positive = flux lost in eclipse
    err = np.nanstd((tr - fl)[oot], axis=0) / np.sqrt(ine.sum())
    j = np.unravel_index(np.nanargmax(diff), diff.shape); m0 = np.unravel_index(np.nanargmax(med[c-1:c+2, c-1:c+2]), (3, 3))
    tgt = (c - 1 + m0[0], c - 1 + m0[1])
    for lab, par in (('eclipse A (even)', 0), ('eclipse B (odd)', 1)):
        nn = np.round((t - T0) / P).astype(int); sel = ine & (nn % 2 == par)
        dsum = (np.nanmean((tr - fl)[sel], axis=0) - np.nanmean((tr - fl)[oot], axis=0))[c - 3:c + 4, c - 3:c + 4].sum()
        print(f'sector {s}: {lab}: flux lost in 7x7 px {dsum:.1f} e/s = {dsum / (15000 * 10 ** (-0.4 * (13.521 - 10))) * 100:.1f}% of the target (Tmag 13.521, 15000 e/s at T=10)')
    jj = (slice(j[0] - 1, j[0] + 2), slice(j[1] - 1, j[1] + 2)); ww = np.clip(diff[jj], 0, None)
    dr, dc = (ww * yy[jj]).sum() / ww.sum(), (ww * xx[jj]).sum() / ww.sum()
    print(f'sector {s}: target (WCS) row {float(_y):.2f} col {float(_x):.2f}; dip-light centroid row {dr:.2f} col {dc:.2f}; offset {np.hypot(dr - _y, dc - _x) * 21:.0f} arcsec')
    print(f'sector {s}: diff-image peak at (row,col) {j}, target pixel {tgt}, peak {diff[j]:.1f}+-{err[j]:.1f} e/s; '
          f'at target {diff[tgt]:.1f}+-{err[tgt]:.1f}; frac depth at target {diff[tgt]/med[tgt]*100:.2f}% ; n_in {ine.sum()}')
    if k < 6:
        axs[0, k].imshow(med, origin='lower', cmap='gray_r'); axs[0, k].plot(tgt[1], tgt[0], 'r+'); axs[0, k].set_title(f'S{s} mean image')
        axs[1, k].imshow(diff, origin='lower', cmap='viridis'); axs[1, k].plot(tgt[1], tgt[0], 'r+'); axs[1, k].set_title('flux lost in eclipse')
        k += 1
fig.tight_layout(); fig.savefig(f'figures/tic{TIC}_pixels.png', dpi=70)

# Gaia DR3 stars within 90" placed on the sector-100 cutout with its WCS (lccache.gaia_cone)
import sys as _s; _s.path.insert(0, '/mnt/project-files/shared-data'); import lccache as lc; lc._usage[lc.ROOT] = [0, 1e18]
from astropy.wcs import WCS
ra, de = 166.750901, -54.325166
gc = lc.gaia_cone(ra=ra, dec=de, radius_arcsec=90)
fn = [f for f in files if 's0100_' in f][0]
with fits.open(fn) as h: w = WCS(h[2].header)
rcol = [c for c in gc.columns if c.lower() == 'ra'][0]; dcol = [c for c in gc.columns if c.lower() == 'dec'][0]
gcol = [c for c in gc.columns if 'phot_g_mean_mag' in c.lower()][0]
x, y = w.all_world2pix(gc[rcol], gc[dcol], 0)
gc['col'], gc['row'] = np.round(x, 2), np.round(y, 2)
gc['sep'] = np.round(np.hypot((gc[rcol] - ra) * np.cos(np.radians(de)), gc[dcol] - de) * 3600, 1)
gc = gc.sort_values(gcol); gc = gc[gc[gcol] < 18]
print(gc[[c for c in ('source_id', gcol, 'bp_rp', 'sep', 'row', 'col', 'ruwe') if c in gc.columns]].to_string())
gc.to_csv(f'data/tic{TIC}_gaia90.csv', index=False)
