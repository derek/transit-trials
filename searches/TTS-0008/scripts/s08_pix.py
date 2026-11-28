"""Step 8: difference image from TESScut FFI cutouts: (out-of-eclipse - in-eclipse) per pixel, folded at
the refined ephemeris. Reports where the dimming happens relative to the target and lists Gaia
sources near the peak. Usage: s08_pix.py TIC P t0 width_min sector"""
import sys, numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
sys.path.insert(0, '/mnt/project-files/shared-data'); import lccache as lc
from astropy.io import fits; from astropy.wcs import WCS
tic, P, t0, wmin, sec = int(sys.argv[1]), float(sys.argv[2]), float(sys.argv[3]), float(sys.argv[4]), int(sys.argv[5])
path = lc.tesscut(tic, sectors=[sec], size=15)[sec]
h = fits.open(path); d = h[1].data; w = WCS(h[2].header)
t = d['TIME']; F = d['FLUX']; q = d['QUALITY']
ok = (q == 0) & np.isfinite(t) & np.all(np.isfinite(F.reshape(len(F), -1)), axis=1)
t, F = t[ok], F[ok]
# remove slow background/pointing trends pixel by pixel (running median over 0.5 d)
from scipy.ndimage import median_filter
dt = np.median(np.diff(t)); k = int(0.5 / dt) | 1
Fd = F - median_filter(F, size=(k, 1, 1), mode='nearest')
ph = ((t - t0) / P + 0.5) % 1 - 0.5
cad = dt * 1440
inn = np.abs(ph * P * 1440) < max(wmin, cad) / 2
out = (np.abs(ph * P * 1440) > 3 * max(wmin, cad)) & (np.abs(ph - 0.5) > 0.1)
diff = np.median(Fd[out], 0) - np.mean(Fd[inn], 0)
err = np.std(Fd[out], 0) / np.sqrt(inn.sum())
z = diff / err
ti = lc.tic_info(tic); ra, dec = float(ti['ra'].iloc[0] if hasattr(ti['ra'], 'iloc') else ti['ra']), float(ti['dec'].iloc[0] if hasattr(ti['dec'], 'iloc') else ti['dec'])
tx, ty = [float(v) for v in w.world_to_pixel_values(ra, dec)]
iy, ix = np.unravel_index(np.nanargmax(z), z.shape)
# flux-weighted centroid of the positive difference around the peak
yy, xx = np.mgrid[0:z.shape[0], 0:z.shape[1]]
m = (np.hypot(yy - iy, xx - ix) <= 2) & (diff > 0)
cx, cy = (diff[m] * xx[m]).sum() / diff[m].sum(), (diff[m] * yy[m]).sum() / diff[m].sum()
cra, cdec = [float(v) for v in w.pixel_to_world_values(cx, cy)]
sep = np.hypot((cra - ra) * np.cos(np.radians(dec)), cdec - dec) * 3600
print(f'TIC {tic} s{sec}: n_in={inn.sum()} cadence={cad:.1f} min, peak z={z[iy, ix]:.1f}, target at px ({tx:.1f},{ty:.1f}), dimming centroid ({cx:.1f},{cy:.1f}) -> {sep:.1f}" from target; z at target px {z[int(round(ty)), int(round(tx))]:.1f}')
g = lc.gaia_cone(tic, radius_arcsec=120)
g['sep_c'] = np.hypot((g.ra - cra) * np.cos(np.radians(dec)), g.dec - cdec) * 3600
print(g.sort_values('sep_c').head(6)[['source_id', 'phot_g_mean_mag', 'sep_arcsec', 'sep_c']].to_string())
fig, ax = plt.subplots(1, 2, figsize=(10, 4.5))
ax[0].imshow(np.median(F, 0), origin='lower'); ax[0].plot(tx, ty, 'r+', ms=14); ax[0].set_title(f'TIC {tic} s{sec} median image (+ = white dwarf)')
im = ax[1].imshow(z, origin='lower', cmap='RdBu_r', vmin=-np.nanmax(np.abs(z)), vmax=np.nanmax(np.abs(z))); ax[1].plot(tx, ty, 'k+', ms=14); ax[1].plot(cx, cy, 'gx', ms=10)
ax[1].set_title('where the light goes missing (z)'); plt.colorbar(im, ax=ax[1]); plt.tight_layout(); plt.savefig(f'./figs/pix_{tic}_s{sec}.png', dpi=80)
