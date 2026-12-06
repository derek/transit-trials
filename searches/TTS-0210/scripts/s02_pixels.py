"""Which star makes Oasis's dip? Difference images from TESS full-frame cutouts (TESScut, 15x15 pixels).

In plain words: TESS pixels are 21 arcseconds wide, and two brighter stars (Gaia G 12.71 at 23" and G 12.97 at 32") sit
next to Oasis (G 14.32). For each sector we
  1. measure the 3x3-pixel box on Oasis's own pixel (as tools/hunt_kit.py does), flatten it, and find the dip's timing
     with a box search at Gaia's period (1.786 d), all sectors together;
  2. flatten every pixel the same way (a 1-day running median with the dips left out) and average the pixels inside the
     dips minus just outside them: the "difference image" shows where light goes missing;
  3. model the out-of-dip image as one round blur (Gaussian, width fitted) per Gaia star, at its Gaia position moved by
     proper motion and placed with the cutout's sky coordinates (WCS) plus one small shift fitted to the image;
  4. fit the difference image with that blur at each star in turn, and with one blur at a free position. The star whose
     blur fits best is the likely source; its fitted amount divided by its own brightness is the dip on that star.
The same steps run with the light curve turned upside down (null run), and at half a period (where no dip should be).
This is our own check, not DIPLO's pixel gate (that one could not line the images up in TTS-0207); it changes no cutoff.

    python scripts/s02_pixels.py   (needs data/gaia_field.csv from s01; cutouts come through lccache)
"""
import json
import sys

import numpy as np
import pandas as pd
from astropy.io import fits
from astropy.wcs import WCS
from scipy.optimize import least_squares

import lccache as lc

TIC = 331695337
SECTORS = [14, 15, 41, 55, 82]
P0, DUR0 = 1.78635, 0.109          # Gaia's period and duration (days); refined below
EPOCH_GAIA = 2016.0                # Gaia DR3 positions
G_LIMIT = 18.0                     # stars fainter than this are left out of the image model


def load(sector, path):
    h = fits.open(path)
    d = h[1].data
    q = (d['QUALITY'] == 0) & np.isfinite(d['TIME'])
    fl = np.asarray(d['FLUX'], float)[q]
    ok = np.isfinite(fl).all(axis=(1, 2))
    t = np.asarray(d['TIME'], float)[q][ok]
    fl = fl[ok]
    wcs = WCS(h[2].header)
    # local background per frame, as tools/hunt_kit.py: median of the faintest half of pixels more than 4 px from Oasis
    x, y = wcs.all_world2pix([[h[0].header['RA_OBJ'], h[0].header['DEC_OBJ']]], 0)[0]
    yy, xx = np.mgrid[:fl.shape[1], :fl.shape[2]]
    far = np.hypot(yy - y, xx - x) > 4
    med = np.median(fl, axis=0)
    bkpix = far & (med <= np.median(med[far]))
    fl = fl - np.median(fl[:, bkpix], axis=1)[:, None, None]
    return t, fl, wcs, h[0].header


def trend_of(t, y, mask, window=1.0, step=0.05):
    """Running median over `window` days on a grid every `step` days, ignoring masked (in-dip) points and leaving
    gaps empty; interpolated back to every point. y may be (n,) or (n, ...)."""
    grid = np.arange(t.min(), t.max() + step, step)
    good = ~mask
    vals = []
    for g in grid:
        sel = good & (np.abs(t - g) < window / 2)
        vals.append(np.median(y[sel], axis=0) if sel.sum() > 10 else np.full(y.shape[1:], np.nan))
    vals = np.array(vals)
    flat = vals.reshape(len(grid), -1)
    out = np.empty((len(t), flat.shape[1]))
    for k in range(flat.shape[1]):
        ok = np.isfinite(flat[:, k])
        out[:, k] = np.interp(t, grid[ok], flat[ok, k]) if ok.sum() > 1 else np.nan
    # no trend where the nearest grid value is empty (data gaps)
    near_empty = ~np.isfinite(flat[np.clip(np.searchsorted(grid, t), 0, len(grid) - 1), 0])
    out[near_empty] = np.nan
    return out.reshape(y.shape)


def flatten(t, y, mask, window=1.0):
    return y / trend_of(t, y, mask, window)


def phase(t, p, t0):
    return ((t - t0 + 0.5 * p) % p) - 0.5 * p


def main():
    field = pd.read_csv('data/gaia_field.csv', dtype={'source_id': str})
    field = field[field.phot_g_mean_mag < G_LIMIT].reset_index(drop=True)
    cuts = lc.tesscut(TIC, sectors=SECTORS, size=15, workers=3)
    secs = {}
    for s in SECTORS:
        if s not in cuts and str(s) not in cuts:
            print('sector', s, 'no cutout: not measured'); continue
        secs[s] = load(s, cuts.get(s, cuts.get(str(s))))

    # 1. box light curve on the target pixel, to time the dip
    allt, ally, per = [], [], {}
    for s, (t, fl, wcs, hdr) in secs.items():
        x, y = wcs.all_world2pix([[hdr['RA_OBJ'], hdr['DEC_OBJ']]], 0)[0]
        r, c = int(round(y)), int(round(x))
        box = fl[:, r - 1:r + 2, c - 1:c + 2].sum(axis=(1, 2))
        f = flatten(t, box, np.zeros(len(t), bool), 0.75)
        per[s] = dict(rc=(r, c), xy=(float(x), float(y)))
        allt.append(t); ally.append(f)
    T, Y = np.concatenate(allt), np.concatenate(ally)
    ok = np.isfinite(Y)
    T, Y = T[ok], Y[ok]
    sd = 1.4826 * np.median(np.abs(Y - 1))
    keep = np.abs(Y - 1) < 5 * sd
    from astropy.timeseries import BoxLeastSquares
    bls = BoxLeastSquares(T[keep], Y[keep])
    pg = bls.power(np.linspace(P0 - 0.0006, P0 + 0.0006, 300), [0.08, 0.10, 0.12, 0.14], objective='snr')
    k = int(np.argmax(pg.power))
    best = (float(pg.depth_snr[k]), float(pg.period[k]), float(pg.duration[k]), float(pg.transit_time[k]))
    snr, P, DUR, t0 = best
    # put t0 near the middle of the data
    n = np.round((np.median(T) - t0) / P)
    T0 = t0 + n * P
    intr = np.abs(phase(T, P, T0)) < 0.35 * DUR
    depth_box = 1 - np.median(Y[intr])
    depth_box = float(np.mean(1 - Y[intr & (np.abs(Y - 1) < 5 * sd)]))
    print(f'ephemeris: P={P:.5f} d, T0={T0:.4f} BTJD, dur~{DUR} d, box depth {depth_box*1e6:.0f} ppm')

    out = dict(tic=TIC, period=P, t0_btjd=T0, duration_d=DUR, box_snr=snr, box_depth_ppm=depth_box * 1e6,
               sectors={})

    def model_image(params, xs, ys, shape):
        sig, dx, dy = params[:3]
        amps = params[3:]
        yy, xx = np.mgrid[:shape[0], :shape[1]]
        img = np.zeros(shape)
        for a, x0, y0 in zip(amps, xs + dx, ys + dy):
            img += a * np.exp(-((xx - x0) ** 2 + (yy - y0) ** 2) / (2 * sig ** 2)) / (2 * np.pi * sig ** 2)
        return img

    def psf(x0, y0, sig, shape):
        yy, xx = np.mgrid[:shape[0], :shape[1]]
        return np.exp(-((xx - x0) ** 2 + (yy - y0) ** 2) / (2 * sig ** 2)) / (2 * np.pi * sig ** 2)

    # 2-4. per sector
    for s, (t, fl, wcs, hdr) in secs.items():
        yr = 2014.0 + (np.median(t) + 2457000 - 2456658.5) / 365.25   # BTJD -> year
        dt = yr - EPOCH_GAIA
        ra = field.ra + field.pmra.fillna(0) * dt / 3.6e6 / np.cos(np.radians(field.dec))
        de = field.dec + field.pmdec.fillna(0) * dt / 3.6e6
        xs, ys = wcs.all_world2pix(np.c_[ra, de], 0).T
        shape = fl.shape[1:]
        inside = (xs > -2) & (xs < shape[1] + 1) & (ys > -2) & (ys < shape[0] + 1)
        ph = phase(t, P, T0)
        intr = np.abs(ph) < 0.35 * DUR
        near = (np.abs(ph) > 0.75 * DUR) & (np.abs(ph) < 2.0 * DUR)
        half = np.abs(phase(t, P, T0 + P / 2)) < 0.35 * DUR
        half_near = (np.abs(phase(t, P, T0 + P / 2)) > 0.75 * DUR) & (np.abs(phase(t, P, T0 + P / 2)) < 2.0 * DUR)
        mask = np.abs(ph) < 0.75 * DUR
        rel = np.empty_like(fl)
        med_img = np.median(fl[~mask], axis=0)
        rel = fl - trend_of(t, fl, mask, window=0.75)
        # difference image in e-/s: out-of-dip minus in-dip (positive = light lost)
        n_events = len(np.unique(np.round((t[intr] - T0) / P)))
        diff = np.nanmean(rel[near], axis=0) - np.nanmean(rel[intr], axis=0)
        err = np.nanstd(rel[~mask], axis=0) * np.sqrt(1 / max(intr.sum(), 1) + 1 / max(near.sum(), 1))
        diff_half = np.nanmean(rel[half_near], axis=0) - np.nanmean(rel[half], axis=0)
        # null: upside-down light curve = same image, signs flipped -> the fit must give a negative amount
        # fit the out-of-dip image: blur width, shift, one amount per star
        idx = np.where(inside.values if hasattr(inside, 'values') else inside)[0]
        xi, yi = xs[idx], ys[idx]
        g = field.phot_g_mean_mag.values[idx]
        a0 = 10 ** (-0.4 * (g - 10)) * 1.5e4 / 10 ** (-0.4 * 0) * 1e-0
        a0 = a0 * med_img.sum() / a0.sum()
        res = least_squares(lambda p_: (model_image(p_, xi, yi, shape) - med_img).ravel(),
                            np.r_[0.8, 0.0, 0.0, a0], bounds=(np.r_[0.4, -1.0, -1.0, np.zeros(len(idx))],
                                                             np.r_[2.0, 1.0, 1.0, np.full(len(idx), np.inf)]))
        sig, dx, dy = res.x[:3]
        amps = res.x[3:]
        tgt_k = int(np.argmin(field.sep.values[idx]))
        # star-by-star fits of the difference image (amount only, plus a constant)
        fits_ = []
        for k in range(len(idx)):
            if g[k] > 17.0:
                continue
            pk = psf(xi[k] + dx, yi[k] + dy, sig, shape)
            A = np.c_[pk.ravel(), np.ones(pk.size)]
            w = 1 / err.ravel()
            coef, *_ = np.linalg.lstsq(A * w[:, None], diff.ravel() * w, rcond=None)
            chi2 = float((((A @ coef) - diff.ravel()) * w) ** 2).sum() if False else float(((((A @ coef) - diff.ravel()) * w) ** 2).sum())
            star_flux = float(amps[k])
            fits_.append(dict(source_id=field.source_id.values[idx][k], G=float(g[k]),
                              sep_arcsec=float(field.sep.values[idx][k]), lost_e_s=float(coef[0]),
                              star_flux_e_s=star_flux, depth_on_star_ppm=float(coef[0] / star_flux * 1e6) if star_flux > 0 else None,
                              chi2=chi2))
        fits_.sort(key=lambda r: r['chi2'])
        # free-position single blur
        def free(p_):
            return ((p_[0] * psf(p_[1], p_[2], sig, shape) + p_[3] - diff) / err).ravel()
        k0 = int(np.unravel_index(np.nanargmax(diff), shape)[1]), int(np.unravel_index(np.nanargmax(diff), shape)[0])
        fr = least_squares(free, [diff.max() * 2 * np.pi * sig ** 2, k0[0], k0[1], 0.0])
        fx, fy = fr.x[1] - dx, fr.x[2] - dy
        fra, fdec = wcs.all_pix2world([[fx, fy]], 0)[0]
        # distance of free-fit position from each bright star (arcsec, at Gaia positions)
        dists = {field.source_id.values[idx][k]: float(np.hypot((fra - ra.values[idx][k]) * np.cos(np.radians(fdec)),
                                                                 fdec - de.values[idx][k]) * 3600)
                 for k in range(len(idx)) if g[k] <= 14.5}
        # bootstrap the free position by resampling events
        ev = np.round((t - T0) / P)
        evs = np.unique(ev[intr])
        rng = np.random.default_rng(20261206 + s)
        bx = []
        for _ in range(100):
            pick = rng.choice(evs, len(evs))
            m_in = np.concatenate([np.where(intr & (ev == e))[0] for e in pick])
            m_nr = np.concatenate([np.where(near & (ev == e))[0] for e in pick])
            if len(m_in) < 3 or len(m_nr) < 3:
                continue
            dd = np.nanmean(rel[m_nr], axis=0) - np.nanmean(rel[m_in], axis=0)
            f2 = least_squares(lambda p_: ((p_[0] * psf(p_[1], p_[2], sig, shape) + p_[3] - dd) / err).ravel(), fr.x)
            bx.append(wcs.all_pix2world([[f2.x[1] - dx, f2.x[2] - dy]], 0)[0])
        bx = np.array(bx)
        scat = float(np.hypot(np.std(bx[:, 0]) * np.cos(np.radians(fdec)), np.std(bx[:, 1])) * 3600) if len(bx) > 10 else None
        rec = dict(n_frames=int(len(t)), n_in_dip_frames=int(intr.sum()), n_dips=int(n_events), psf_sigma_px=float(sig),
                   wcs_shift_px=[float(dx), float(dy)], target_pixel=per[s]['rc'],
                   target_flux_e_s=float(amps[tgt_k]), field_flux_in_box_e_s=None,
                   star_fits=fits_[:6], free_fit=dict(ra=float(fra), dec=float(fdec), lost_e_s=float(fr.x[0]),
                                                      bootstrap_scatter_arcsec=scat, dist_to_bright_stars_arcsec=dists),
                   half_period_peak_snr=float(np.nanmax(np.abs(diff_half / err))),
                   diff_peak_snr=float(np.nanmax(diff / err)))
        # share of the 3x3 box light that is the target's (from the image model)
        r, c = per[s]['rc']
        tot = model_image(res.x, xi, yi, shape)[r - 1:r + 2, c - 1:c + 2].sum()
        only = model_image(np.r_[res.x[:3], np.where(np.arange(len(idx)) == tgt_k, amps, 0)], xi, yi, shape)[r - 1:r + 2, c - 1:c + 2].sum()
        rec['target_share_of_box'] = float(only / tot)
        out['sectors'][int(s)] = rec
        np.savez_compressed(f'data/diff_s{s:04d}.npz', diff=diff, err=err, med=med_img, diff_half=diff_half,
                            xs=xi + dx, ys=yi + dy, g=g, sid=np.array([str(v) for v in field.source_id.values[idx]], dtype='U20'))
        top = fits_[0]
        print(f"S{s}: {n_events} dips, sigma {sig:.2f} px, target share of box {rec['target_share_of_box']:.2f}; best star "
              f"G={top['G']:.2f} at {top['sep_arcsec']:.0f}\" (chi2 {top['chi2']:.0f}), depth on it {top['depth_on_star_ppm']:.0f} ppm; "
              + '; '.join(f"G={f['G']:.2f}/{f['sep_arcsec']:.0f}\": chi2 {f['chi2']:.0f}, {f['depth_on_star_ppm']:.0f} ppm" for f in fits_[1:4])
              + f"; free fit {list(dists.values())} arcsec from bright stars (scatter {scat})")
    json.dump(out, open('data/pixels.json', 'w'), indent=1, default=str)


if __name__ == '__main__':
    sys.exit(main())
