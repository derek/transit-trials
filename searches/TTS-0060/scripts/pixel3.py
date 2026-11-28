"""Pixel-level source test (adapted from searches/TTS-0002/stellar-retest-2026-11-26/scripts/pixel.py).
Per sector (TESScut 15x15 FFI cut-out): per-pixel detrend with eclipses masked -> difference image
(flux lost during eclipse), using each eclipse's own measured time from the timing run (big-timing-change rule).
 (1) free-position Gaussian fit -> offset of the lost light from the target (arcsec);
 (2) every Gaia DR3 source within 100" tested as the sole source (fixed position, free amplitude), chi2 summed over sectors;
 (3) faint-neighbour limit: dmag_max = -2.5 log10(lost/target flux).
Pixel errors: scatter of means of 60 random out-of-eclipse sets of the same size (red noise).
Saturated stars: pixels above SAT e/s in the out-of-eclipse image are dropped from every fit."""
import sys, glob, numpy as np, pandas as pd, json
from astropy.io import fits; from astropy.wcs import WCS
from astropy.coordinates import SkyCoord; import astropy.units as u
from scipy.optimize import least_squares; from scipy.ndimage import median_filter
sys.path.insert(0, '/home/user/transit-trials/tools'); import lccache as lc
tic = int(sys.argv[1]); SAT = float(sys.argv[2]) if len(sys.argv) > 2 else np.inf
OUT = '/root/work2/pixel'
NB = pd.read_csv(f'{OUT}/gaia100_{tic}.csv').rename(columns={'sep_arcsec': 'sep'})
NB = NB[np.isfinite(NB.phot_g_mean_mag)].sort_values('sep').reset_index(drop=True)
tgt = NB.iloc[0]; assert tgt.sep < 2, tgt.sep
S0 = pd.read_csv('/home/user/transit-trials/searches/TTS-0060/data/etv_summary.csv').set_index('tic').loc[tic]
dur = 2 * S0.half_d / 1.1
z = np.load(f'/root/work2/etv/{tic}.npz')
TE = np.concatenate([z[k][z[k][:, -2] > 0, 1] for k in ('p', 's') if k in z.files])   # measured eclipse mid-times, good eclipses
Pu = S0.P_used
rows = []; per_src = {}
d = lc._b("tesscut", lc._bucket(tic), "tic%d" % tic)
for fn in sorted(glob.glob(f'{d}/s*_15x15.fits')):
    s = int(fn.split('/s')[-1][:4])
    h = fits.open(fn); D_ = h[1].data; w = WCS(h[2].header)
    t = D_['TIME']; fl = D_['FLUX'].astype(float)
    ok = np.isfinite(t) & np.all(np.isfinite(fl), axis=(1, 2)) & (D_['QUALITY'] == 0)
    t, fl = t[ok], fl[ok]
    if len(t) < 200: continue
    E = TE[(TE > t.min() - 1) & (TE < t.max() + 1)]
    if len(E) < 2: continue
    # fill eclipses that were not timed (gaps between good ones) from the local period, so they get masked too
    allE = np.concatenate([E + n * Pu for n in range(-60, 61)])
    allE = allE[(allE > t.min() - 1) & (allE < t.max() + 1)]
    dtE = np.min(np.abs(t[:, None] - E[None, :]), axis=1)            # distance to a measured eclipse
    dtA = np.min(np.abs(t[:, None] - allE[None, :]), axis=1)         # distance to any predicted eclipse
    ine = dtE < 0.3 * dur; msk = dtA < 0.75 * dur
    yr = 2000 + (t.mean() + 2457000 - 2451545) / 365.25; dt = yr - 2016.0
    ra = NB.ra + np.nan_to_num(NB.pmra) * dt / 3.6e6 / np.cos(np.radians(NB.dec)); de = NB.dec + np.nan_to_num(NB.pmdec) * dt / 3.6e6
    px, py = w.world_to_pixel(SkyCoord(ra.values * u.deg, de.values * u.deg))
    ny, nx = fl.shape[1:]; yy, xx = np.mgrid[:ny, :nx]
    inside = (px > -1) & (px < nx) & (py > -1) & (py < ny)
    if ine.sum() < 5: continue
    F = fl.reshape(len(t), -1); Rr = np.full_like(F, np.nan)
    for seg in np.split(np.arange(len(t)), np.where(np.diff(t) > 0.3)[0] + 1):
        if (~msk[seg]).sum() < 20: continue
        cad = np.median(np.diff(t[seg])); n = int(max(4 * dur, 0.5) / cad) | 1
        for j in range(F.shape[1]):
            y = F[seg, j].copy(); m = msk[seg]; y[m] = np.interp(t[seg][m], t[seg][~m], y[~m])
            Rr[seg, j] = F[seg, j] - median_filter(y, size=n, mode='nearest')
    good = np.isfinite(Rr[:, 0])
    D = -np.nanmean(Rr[ine & good], 0).reshape(ny, nx)
    oo = good & ~msk
    rng = np.random.default_rng(0); nin = (ine & good).sum(); idx = np.where(oo)[0]
    if len(idx) < nin + 10: continue
    sims = np.array([np.nanmean(Rr[rng.choice(idx, nin, replace=False)], 0) for _ in range(60)])
    Err = np.std(sims, 0).reshape(ny, nx)
    O = np.nanmedian(fl[oo], 0)
    use = (O < SAT) & np.isfinite(Err) & (Err > 0)
    gsel = inside & (NB.phot_g_mean_mag.values < tgt.phot_g_mean_mag + 6)
    gf = 10 ** (-0.4 * (NB.phot_g_mean_mag.values[gsel] - tgt.phot_g_mean_mag))
    def dm(p):
        a, ddx, ddy, sg, bg = p
        mdl = bg + a * sum(f_ * np.exp(-((xx - x_ - ddx) ** 2 + (yy - y_ - ddy) ** 2) / (2 * sg * sg)) for f_, x_, y_ in zip(gf, px[gsel], py[gsel]))
        return (((mdl - O) / np.sqrt(np.abs(O) + 100))[use]).ravel()
    r0 = least_squares(dm, [O[use].max(), 0, 0, 0.8, np.median(O)], bounds=([0, -1.5, -1.5, 0.4, -1e5], [1e9, 1.5, 1.5, 2.0, 1e6]))
    a, ddx, ddy, sg, bg = r0.x
    pxs, pys = px + ddx, py + ddy
    Ftgt = a * 2 * np.pi * sg * sg
    box = (np.abs(xx - pxs[0]) < 5.5) & (np.abs(yy - pys[0]) < 5.5) & use
    G = lambda x0, y0: np.exp(-((xx - x0) ** 2 + (yy - y0) ** 2) / (2 * sg * sg))
    def fr(p): return ((p[0] * G(p[1], p[2]) + p[3] - D) / Err)[box]
    best = None
    for x0, y0 in [(pxs[0], pys[0])] + [(pxs[0] + u_, pys[0] + v_) for u_ in (-2, 2) for v_ in (-2, 2)]:
        r1 = least_squares(fr, [max(D[box].max(), 1), x0, y0, 0])
        if best is None or r1.cost < best.cost: best = r1
    J = best.jac; cov = np.linalg.pinv(J.T @ J) * max(2 * best.cost / (box.sum() - 4), 1)
    sky = w.pixel_to_world(best.x[1] - ddx, best.x[2] - ddy)
    tg = SkyCoord(ra.values[0] * u.deg, de.values[0] * u.deg)
    off = tg.separation(sky).arcsec; eoff = 21 * np.sqrt((cov[1, 1] + cov[2, 2]) / 2)
    lost = best.x[0] * 2 * np.pi * sg * sg
    cand = np.where((NB.sep.values < 100) & inside)[0]
    for j in cand:
        M = np.vstack([G(pxs[j], pys[j])[box], np.ones(box.sum())]).T / Err[box][:, None]
        coef, *_ = np.linalg.lstsq(M, D[box] / Err[box], rcond=None)
        chi = np.sum((M @ coef - D[box] / Err[box]) ** 2)
        per_src.setdefault(j, []).append((s, chi, coef[0] * 2 * np.pi * sg * sg))
    dra = (sky.ra.deg - ra.values[0]) * np.cos(np.radians(de.values[0])) * 3600; dde = (sky.dec.deg - de.values[0]) * 3600
    rows.append(dict(sector=s, dra=dra, dde=dde, n_in=int(nin), n_pix_used=int(box.sum()), n_sat=int((~(O < SAT)).sum()), psf_sigma_px=sg,
                     target_flux=Ftgt, lost_flux=lost, lost_snr=best.x[0] / np.sqrt(cov[0, 0]),
                     depth_vs_target=lost / Ftgt, centroid_offset_arcsec=off, offset_err_arcsec=eoff))
S = pd.DataFrame(rows)
H = []
for j, v in per_src.items():
    v = pd.DataFrame(v, columns=['s', 'chi', 'amp'])
    H.append(dict(gaia=NB.source_id[j], sep=NB.sep[j], G=NB.phot_g_mean_mag[j], dG=NB.phot_g_mean_mag[j] - tgt.phot_g_mean_mag, nsec=len(v), chi2=v.chi.sum(), amp_med=v.amp.median()))
H = pd.DataFrame(H); H = H[H.nsec == H.nsec.max()]
H['dchi2_vs_target'] = H.chi2 - H.chi2[H.sep == H.sep.min()].values[0]
H = H.sort_values('chi2')
dep = np.median(S.depth_vs_target); dTmax = -2.5 * np.log10(min(dep, 1))
w_ = 1 / S.offset_err_arcsec ** 2; moff = np.sum(S.centroid_offset_arcsec * w_) / w_.sum()
bright = H[(H.sep > 1) & (H.dG < dTmax + 0.5)]
mra, mde = S.dra.mean(), S.dde.mean(); era, ede = S.dra.std(ddof=1) / np.sqrt(len(S)), S.dde.std(ddof=1) / np.sqrt(len(S))
summary = dict(tic=tic, mean_dra_arcsec=float(mra), mean_dde_arcsec=float(mde), mean_offset_arcsec=float(np.hypot(mra, mde)), mean_offset_err_arcsec=float(np.hypot(era, ede) / np.sqrt(2)), sectors=len(S), median_depth_vs_target=dep, faintest_possible_source_dmag=dTmax,
               median_offset_arcsec=float(np.median(S.centroid_offset_arcsec)), wmean_offset_arcsec=float(moff), offset_err_arcsec=float(1 / np.sqrt(w_.sum())),
               best_source_is_target=bool(H.iloc[0].sep < 1), runner_up_sep=float(H.iloc[1].sep) if len(H) > 1 else np.nan,
               runner_up_dchi2=float(H.iloc[1].dchi2_vs_target) if len(H) > 1 else np.nan,
               n_gaia_within_100_bright_enough=int(len(bright)), min_dchi2_bright_enough=float(bright.dchi2_vs_target.min()) if len(bright) else np.nan,
               saturation_cut=SAT)
print(S.round(3).to_string(index=False)); print(H.head(6).round(2).to_string(index=False)); print(summary)
S.to_csv(f'{OUT}/pixel_{tic}_sectors.csv', index=False); H.to_csv(f'{OUT}/pixel_{tic}_hypotheses.csv', index=False)
json.dump(summary, open(f'{OUT}/pixel_{tic}_summary.json', 'w'), indent=1)
