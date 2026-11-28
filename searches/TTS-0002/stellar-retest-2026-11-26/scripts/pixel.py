"""Pixel-level source test for all six stars (new in re-test).
Per sector (TESScut 15x15): per-pixel detrend with eclipses masked -> difference image (flux lost during eclipse).
 (1) free-position Gaussian fit -> where the lost light comes from, offset from the target in arcsec;
 (2) every Gaia DR3 source within 100" tested as the sole source (fixed position, free amplitude): chi2 summed over sectors;
 (3) faint-neighbour limit: a source can only cause the dip if its own flux >= flux lost; so anything fainter than
     dT_max = -2.5 log10(lost/target flux) is ruled out regardless of position.
PSF = circular Gaussian, width and pointing offset fitted to the out-of-eclipse image using Gaia fluxes."""
import sys, glob, pickle, numpy as np, pandas as pd
from astropy.io import fits; from astropy.wcs import WCS
from astropy.coordinates import SkyCoord; import astropy.units as u
from scipy.optimize import least_squares; from scipy.ndimage import median_filter
sys.path.insert(0, 'scripts')
tic = int(sys.argv[1])
NB = pd.read_csv('out/gaia_neighbours.csv'); NB = NB[NB.tic == tic].copy()
NB = NB[np.isfinite(NB.phot_g_mean_mag)].sort_values('sep').reset_index(drop=True)
tgt = NB.iloc[0]
EB = {53820968: dict(P=4.992027, T0=2202.2618, sec=0.5, dur=0.10), 64143368: dict(P=6.620050, T0=2203.9768, sec=0.5248, dur=0.147)}
if tic in EB:
    c = EB[tic]
    def ecl_times(t):
        out = []
        for ph in (0, c['sec']):
            k = np.arange(np.floor((t.min() - c['T0']) / c['P']) - 1, np.ceil((t.max() - c['T0']) / c['P']) + 2)
            out.append(c['T0'] + (k + ph) * c['P'])
        return np.concatenate(out)
    dur = c['dur']
else:
    from config import CFG
    R = pickle.load(open(f'out/real_{tic}.pkl', 'rb')); cf = CFG[tic]
    allT = []
    for df, (off, half), eph in zip(R['dfs'], cf['ecl'], R['ephs']):
        oc_t, oc_v = df['T'].values, df.oc.values
        def pred(t, eph=eph, oc_t=oc_t, oc_v=oc_v):
            k = np.arange(np.floor((t.min() - eph[0]) / eph[1]) - 1, np.ceil((t.max() - eph[0]) / eph[1]) + 2)
            T = eph[0] + k * eph[1]; return T + np.interp(T, oc_t, oc_v)
        allT.append(pred)
    def ecl_times(t): return np.concatenate([p(t) for p in allT])
    dur = 2 * cf['ecl'][0][1] / 1.1
rows = []; per_src = {}
for fn in sorted(glob.glob(f'cut/{tic}_s*.fits'), key=lambda x: int(x.split('_s')[-1][:-5])):
    s = int(fn.split('_s')[-1][:-5])
    h = fits.open(fn); d = h[1].data; w = WCS(h[2].header)
    t = d['TIME']; fl = d['FLUX'].astype(float)
    ok = np.isfinite(t) & np.all(np.isfinite(fl), axis=(1, 2)) & (d['QUALITY'] == 0)
    t, fl = t[ok], fl[ok]
    if len(t) < 200: continue
    yr = 2000 + (t.mean() + 2457000 - 2451545) / 365.25
    dt = yr - 2016.0
    ra = NB.ra + np.nan_to_num(NB.pmra) * dt / 3.6e6 / np.cos(np.radians(NB.dec)); de = NB.dec + np.nan_to_num(NB.pmdec) * dt / 3.6e6
    px, py = w.world_to_pixel(SkyCoord(ra.values * u.deg, de.values * u.deg))
    ny, nx = fl.shape[1:]; yy, xx = np.mgrid[:ny, :nx]
    inside = (px > -1) & (px < nx) & (py > -1) & (py < ny)
    E = ecl_times(t); dtE = np.min(np.abs(t[:, None] - E[None, :]), axis=1)
    ine = dtE < 0.3 * dur; msk = dtE < 0.75 * dur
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
    # error per pixel: scatter of means of random out-of-eclipse sets of the same size (captures red noise)
    rng = np.random.default_rng(0); nin = (ine & good).sum(); idx = np.where(oo)[0]
    sims = np.array([np.nanmean(Rr[rng.choice(idx, nin, replace=False)], 0) for _ in range(60)])
    Err = np.std(sims, 0).reshape(ny, nx)
    O = np.nanmedian(fl[oo], 0)
    # PSF fit to direct image: Gaia sources G<G_t+6 in/near cutout
    gsel = inside & (NB.phot_g_mean_mag.values < tgt.phot_g_mean_mag + 6)
    gf = 10 ** (-0.4 * (NB.phot_g_mean_mag.values[gsel] - tgt.phot_g_mean_mag))
    def dm(p):
        a, ddx, ddy, sg, bg = p
        mdl = bg + a * sum(f_ * np.exp(-((xx - x_ - ddx) ** 2 + (yy - y_ - ddy) ** 2) / (2 * sg * sg)) for f_, x_, y_ in zip(gf, px[gsel], py[gsel]))
        return ((mdl - O) / np.sqrt(np.abs(O) + 100)).ravel()
    r0 = least_squares(dm, [O.max(), 0, 0, 0.8, np.median(O)], bounds=([0, -1.5, -1.5, 0.4, -1e5], [1e8, 1.5, 1.5, 2.0, 1e6]))
    a, ddx, ddy, sg, bg = r0.x
    pxs, pys = px + ddx, py + ddy
    Ftgt = a * 2 * np.pi * sg * sg  # target flux (e/s) in the PSF model
    box = (np.abs(xx - pxs[0]) < 5.5) & (np.abs(yy - pys[0]) < 5.5)
    G = lambda x0, y0: np.exp(-((xx - x0) ** 2 + (yy - y0) ** 2) / (2 * sg * sg))
    # free-position fit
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
    # fixed-position hypotheses
    cand = np.where((NB.sep.values < 100) & inside)[0]
    for j in cand:
        M = np.vstack([G(pxs[j], pys[j])[box], np.ones(box.sum())]).T / Err[box][:, None]
        coef, res, *_ = np.linalg.lstsq(M, D[box] / Err[box], rcond=None)
        chi = np.sum((M @ coef - D[box] / Err[box]) ** 2)
        per_src.setdefault(j, []).append((s, chi, coef[0] * 2 * np.pi * sg * sg))
    # joint fit: target + every Gaia source bright enough to matter (dG < 3) within 100"
    jj = [0] + [j for j in cand if j != 0 and NB.phot_g_mean_mag.values[j] - tgt.phot_g_mean_mag < 3]
    M = np.vstack([G(pxs[j], pys[j])[box] for j in jj] + [np.ones(box.sum())]).T / Err[box][:, None]
    cj, *_ = np.linalg.lstsq(M, D[box] / Err[box], rcond=None); cvj = np.linalg.pinv(M.T @ M)
    joint = {f'joint_{NB.source_id[j]}': cj[i] * 2 * np.pi * sg * sg for i, j in enumerate(jj)}
    joint.update({f'jointerr_{NB.source_id[j]}': np.sqrt(cvj[i, i]) * 2 * np.pi * sg * sg for i, j in enumerate(jj)})
    dra = (sky.ra.deg - ra.values[0]) * np.cos(np.radians(de.values[0])) * 3600; dde = (sky.dec.deg - de.values[0]) * 3600
    rows.append(dict(sector=s, dra=dra, dde=dde, **joint, n_in=int(nin), psf_sigma_px=sg, target_flux=Ftgt, lost_flux=lost, lost_snr=best.x[0] / np.sqrt(cov[0, 0]),
                     depth_vs_target=lost / Ftgt, centroid_offset_arcsec=off, offset_err_arcsec=eoff))
S = pd.DataFrame(rows)
print(S.round(3).to_string(index=False))
# combine hypotheses over sectors (only sectors where every candidate was evaluated)
H = []
for j, v in per_src.items():
    v = pd.DataFrame(v, columns=['s', 'chi', 'amp'])
    H.append(dict(gaia=NB.source_id[j], sep=NB.sep[j], G=NB.phot_g_mean_mag[j], dG=NB.phot_g_mean_mag[j] - tgt.phot_g_mean_mag, nsec=len(v), chi2=v.chi.sum(), amp_med=v.amp.median()))
H = pd.DataFrame(H); H = H[H.nsec == H.nsec.max()]
H['dchi2_vs_target'] = H.chi2 - H.chi2[H.sep == H.sep.min()].values[0]
H = H.sort_values('chi2')
dep = np.median(S.depth_vs_target); dTmax = -2.5 * np.log10(min(dep, 1))
w_ = 1 / S.offset_err_arcsec ** 2; moff = np.sum(S.centroid_offset_arcsec * w_) / w_.sum()
summary = dict(tic=int(tic), sectors=len(S), median_depth_vs_target=dep, faintest_possible_source_dmag=dTmax,
               median_offset_arcsec=float(np.median(S.centroid_offset_arcsec)), wmean_offset_arcsec=float(moff), offset_err_arcsec=float(1 / np.sqrt(w_.sum())),
               best_source_is_target=bool(H.iloc[0].sep < 1), runner_up_sep=float(H.iloc[1].sep) if len(H) > 1 else np.nan,
               runner_up_dchi2=float(H.iloc[1].dchi2_vs_target) if len(H) > 1 else np.nan,
               n_gaia_within_100_bright_enough=int(((H.sep > 1) & (H.dG < dTmax + 0.5)).sum()))
print(H.head(6).round(2).to_string(index=False)); print(summary)
S.to_csv(f'out/pixel_{tic}_sectors.csv', index=False); H.to_csv(f'out/pixel_{tic}_hypotheses.csv', index=False)
pd.Series(summary).to_json(f'out/pixel_{tic}_summary.json')
