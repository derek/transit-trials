# Pixel tests (generalised from toi-revet/TIC279475441/scripts/diffcen.py + hostfit.py, which came from run 2's
# candidate2 scripts). Per TESScut sector: detrend every pixel (transit-masked running median, window
# max(0.5 d, 3x duration)), difference image (out-of-transit minus in-transit) with per-pixel noise; (a) free PSF
# fit -> dip offset from the target's own out-of-transit position; (b) host fit: one PSF fixed at each Gaia star
# within 100", chi2 summed over sectors. usage: s_pix.py <TIC> [inject=none|target|nbr]
#   inject=target: fake dip (1.5x depth) on the target; nbr: same lost flux on the brightest Gaia neighbour 10-60" away.
import sys, glob, numpy as np, pandas as pd
from common import *
from astropy.io import fits; from astropy.wcs import WCS
from astropy.coordinates import SkyCoord; import astropy.units as u
from scipy.optimize import least_squares
from scipy.ndimage import median_filter
tic = int(sys.argv[1]); inj = sys.argv[2] if len(sys.argv) > 2 else 'none'; tag = inj
OFF = float(os.environ.get('PIX_OFF', '0.37')); SCALE = float(os.environ.get('PIX_SCALE', '1.5')); NBR_ID = os.environ.get('NBR_ID', '')
if 'PIX_OFF' in os.environ or 'NBR_ID' in os.environ: tag = f'{inj}{NBR_ID[-6:] if inj=="nbr" else ""}_o{OFF:.2f}_x{SCALE:.1f}'
tg = target(tic); st = load(tic, 'star.json'); P, T0, D = tg['P'], tg['T0'], tg['dur_h'] / 24
if inj != 'none': T0 = T0 + OFF * P     # fake dips away from the real ones
RA, DE, PMRA, PMDE = st['gaia']['ra'], st['gaia']['dec'], st['gaia']['pmra'], st['gaia']['pmdec']
gc = lc.gaia_cone(ra=RA, dec=DE, radius_arcsec=120).copy()
gc['sep'] = gc['sep_arcsec']; G0 = st['inputs']['G']; gc['dG'] = gc['phot_g_mean_mag'] - G0
c0 = SkyCoord(RA * u.deg, DE * u.deg); gc['pa'] = [c0.position_angle(SkyCoord(a * u.deg, b * u.deg)).deg for a, b in zip(gc.ra, gc.dec)]
nb = gc[(gc.sep > 10) & (gc.sep < 60)].sort_values('phot_g_mean_mag')
NB = nb.iloc[0] if len(nb) else None
if NBR_ID: NB = gc[gc.source_id.astype('int64').astype(str) == NBR_ID].iloc[0]
dep0 = SCALE * tg['depth_ppm'] * 1e-6
cuts = lc.tesscut(tic, size=15, sectors=None) if False else None
paths = sorted(glob.glob(os.path.expanduser(f'~/.cache/lccache/tesscut/*/tic{tic}/s*_15x15.fits')))
def psf(xx, yy, x0, y0, s): return np.exp(-((xx - x0) ** 2 + (yy - y0) ** 2) / (2 * s * s))
res = []; stack = []
for fn in paths:
    sec = int(os.path.basename(fn)[1:5])
    try:
        h = fits.open(fn); d = h[1].data; w = WCS(h[2].header)
    except Exception as e: print('bad file', fn, e); continue
    t = d['TIME']; fl = d['FLUX'].astype(float); q = (d['QUALITY'] == 0) & np.isfinite(t) & np.all(np.isfinite(fl), axis=(1, 2)); t = t[q]; fl = fl[q]
    if len(t) < 200: continue
    yr = 2000 + (np.median(t) + 2457000 - 2451544.5) / 365.25; dt = yr - 2016
    tc = SkyCoord((RA + PMRA * dt / 3.6e6 / np.cos(np.radians(DE))) * u.deg, (DE + PMDE * dt / 3.6e6) * u.deg)
    px, py = [float(v) for v in w.world_to_pixel(tc)]
    O0 = np.median(fl, 0); yy, xx = np.mgrid[:O0.shape[0], :O0.shape[1]]
    x = phase(t, P, T0); ine = np.abs(x) < 0.35 * D; intr = np.abs(x) < 0.8 * D
    xr = phase(t, P, tg['T0']); real_tr = np.abs(xr) < 0.8 * D          # real transits (differs from x only for injections)
    if ine.sum() < 3: continue
    box = (np.abs(xx - px) <= 2.5) & (np.abs(yy - py) <= 2.5)
    if inj != 'none':
        ro = least_squares(lambda p: ((p[0] * psf(xx, yy, p[1], p[2], p[3]) + p[4] - O0)[box]), [O0[box].max(), px, py, 0.8, np.median(O0)],
                           bounds=([0, px - 1.5, py - 1.5, 0.4, -np.inf], [np.inf, px + 1.5, py + 1.5, 2, np.inf]))
        A0, ox0, oy0, s0 = ro.x[:4]
        if np.hypot(ox0 - px, oy0 - py) * 21 > 10: ox0, oy0 = px, py     # crowded: light centroid is not the target; use WCS
        if inj == 'target': X, Y, amp = ox0, oy0, dep0 * A0
        else:
            X, Y = [float(v) for v in w.world_to_pixel(SkyCoord(NB.ra * u.deg, NB.dec * u.deg))]; X += ox0 - px; Y += oy0 - py; amp = dep0 * A0
        fl = fl.copy(); fl[np.abs(x) < 0.5 * D] -= amp * psf(xx, yy, X, Y, s0)[None]
    cad = np.median(np.diff(t)); n = int(max(0.5, 3 * D) / cad) | 1; R = np.empty_like(fl)
    for seg in np.split(np.arange(len(t)), np.where(np.diff(t) > 0.3)[0] + 1):
        if len(seg) < n // 2 or (intr | real_tr)[seg].all(): R[seg] = np.nan; continue
        y = fl[seg].copy(); m = (intr | real_tr)[seg]; tt = t[seg]
        if m.any():
            yf = y.reshape(len(seg), -1)
            for j in range(yf.shape[1]): yf[m, j] = np.interp(tt[m], tt[~m], yf[~m, j])
            y = yf.reshape(y.shape)
        R[seg] = fl[seg] - median_filter(y, size=(n, 1, 1), mode='nearest')
    g = np.all(np.isfinite(R), axis=(1, 2)); oot = g & ~intr; a = g & ine
    if a.sum() < 3: continue
    Dimg = -R[a].mean(0)
    # empirical per-pixel noise (includes red noise): the same difference image at 30 phases with no transit
    nulls = []
    for off in np.linspace(0.12, 0.88, 30):
        xn = phase(t, P, T0 + off * P); an = g & (np.abs(xn) < 0.35 * D) & ~real_tr & ~intr
        if an.sum() >= max(3, a.sum() // 2): nulls.append(-R[an].mean(0) * np.sqrt(an.sum() / a.sum()))
    if len(nulls) < 8: continue
    E = np.std(np.array(nulls), axis=0, ddof=1); Ew = R[oot].std(0) / np.sqrt(a.sum())
    E = np.fmax(E, Ew)   # never below the white-noise level (a sector with collapsed null images would otherwise dominate)
    bad = ~(np.isfinite(E) & (E > 0) & np.isfinite(Dimg)); E[bad] = 1e30; Dimg[bad] = 0
    O = np.median(fl[oot], 0)
    ro = least_squares(lambda p: ((p[0] * psf(xx, yy, p[1], p[2], p[3]) + p[4] - O)[box]), [O[box].max(), px, py, 0.8, np.median(O)],
                       bounds=([0, px - 1.5, py - 1.5, 0.4, -np.inf], [np.inf, px + 1.5, py + 1.5, 2, np.inf]))
    A0, ox, oy, s = ro.x[:4]
    crowded = bool(np.hypot(ox - px, oy - py) * 21 > 10)
    if crowded: ox, oy = px, py          # light centroid pulled by a brighter neighbour: use the WCS position instead
    rd = least_squares(lambda p: ((p[0] * psf(xx, yy, p[1], p[2], s) + p[3] - Dimg) / E).ravel(), [max(Dimg[box].max(), 1e-3), ox, oy, 0],
                       bounds=([-np.inf, ox - 3, oy - 3, -np.inf], [np.inf, ox + 3, oy + 3, np.inf]))
    J = rd.jac; cov = np.linalg.pinv(J.T @ J) * max(np.sum(rd.fun ** 2) / (rd.fun.size - 4), 1)
    cA = w.pixel_to_world(ox, oy); cB = w.pixel_to_world(rd.x[1], rd.x[2])
    dE = (cB.ra.deg - cA.ra.deg) * np.cos(np.radians(DE)) * 3600; dN = (cB.dec.deg - cA.dec.deg) * 3600
    ex, ey = np.sqrt(cov[1, 1]) * 21.0, np.sqrt(cov[2, 2]) * 21.0
    r_ = dict(sector=sec, nin=int(a.sum()), depth=float(rd.x[0] / A0), depth_e=float(np.sqrt(cov[0, 0]) / A0), dE=float(dE), dN=float(dN),
              err=float(np.hypot(ex, ey) / np.sqrt(2)), oot_offset_from_gaia=float(cA.separation(tc).arcsec), psf_sigma=float(s), crowded=crowded,
              noise_ratio_emp_over_white=float(np.median(E[~bad] / Ew[~bad])), n_null=len(nulls))
    res.append(r_); stack.append((sec, Dimg, E, O, px, py, ox, oy, yr, w))
    print(sec, {k: round(v, 4) if isinstance(v, float) else v for k, v in r_.items()}, flush=True)
import pickle
pickle.dump([(sec, Dimg, E, O, px, py, ox, oy, yr, w.to_header_string()) for sec, Dimg, E, O, px, py, ox, oy, yr, w in stack], open(os.path.join(wdir(tic), f'stack_{tag}.pkl'), 'wb'))
summ = dict(tag=tag, n_files=len(paths), neighbour=None if NB is None else dict(source_id=str(int(NB.source_id)), G=float(NB.phot_g_mean_mag), sep=float(NB.sep)))
r = [x for x in res if x['err'] < 60 and x['psf_sigma'] < 1.5 and (x['oot_offset_from_gaia'] < 10 or x['crowded'])]
if len(r) < 2:
    summ['outcome'] = 'unmeasured'; summ['reason'] = f'only {len(r)} usable sectors'
else:
    w_ = np.array([1 / x['err'] ** 2 for x in r]); dE = np.array([x['dE'] for x in r]); dN = np.array([x['dN'] for x in r])
    mE = np.sum(w_ * dE) / w_.sum(); mN = np.sum(w_ * dN) / w_.sum(); e = 1 / np.sqrt(w_.sum())
    chi = np.sum(w_ * ((dE - mE) ** 2 + (dN - mN) ** 2)) / (2 * len(r) - 2); ee = e * max(1, np.sqrt(chi))
    summ.update(sectors_used=[x['sector'] for x in r], mean_dE=float(mE), mean_dN=float(mN), err=float(ee), chi2r=float(chi), offset=float(np.hypot(mE, mN)), offset_sigma=float(np.hypot(mE, mN) / ee))
    dd = np.array([x['depth'] for x in r]); de = np.array([x['depth_e'] for x in r]); ww = 1 / de ** 2
    summ['psf_depth_ppm'] = float(np.sum(ww * dd) / ww.sum() * 1e6); summ['psf_depth_err_ppm'] = float(1e6 / np.sqrt(ww.sum()))
    # host fit
    # Host fit on pixels within 4 px (84") of the target only (edge pixels of a cutout carry scattered-light structure
    # that otherwise dominates), and each sector's chi2 divided by the best model's reduced chi2 (>= 1), so that
    # differences are in calibrated units and no single noisy sector dominates.
    cand = gc[gc.sep < 100].copy().reset_index(drop=True); tot = np.zeros(len(cand)); null = 0.0; used = set(x['sector'] for x in r); scales = {}
    for sec, Dimg, E, O, px, py, ox, oy, yr, w in stack:
        if sec not in used: continue
        dd_ = [x for x in res if x['sector'] == sec][0]; yy, xx = np.mgrid[:O.shape[0], :O.shape[1]]; dt = yr - 2016
        win = (np.hypot(xx - ox, yy - oy) <= 4.0) & (E < 1e29); b = (Dimg / E)[win]; ch = np.zeros(len(cand))
        for i, rr in cand.iterrows():
            c = SkyCoord((rr.ra + np.nan_to_num(rr.pmra) * dt / 3.6e6 / np.cos(np.radians(rr.dec))) * u.deg, (rr.dec + np.nan_to_num(rr.pmdec) * dt / 3.6e6) * u.deg)
            X, Y = [float(v) for v in w.world_to_pixel(c)]; X += ox - px; Y += oy - py
            M = np.vstack([psf(xx, yy, X, Y, dd_['psf_sigma'])[win], np.ones(win.sum())]).T / E[win][:, None]
            aa, *_ = np.linalg.lstsq(M, b, rcond=None); ch[i] = np.sum((b - M @ aa) ** 2)
        sc = max(1.0, ch.min() / (win.sum() - 2)); scales[int(sec)] = sc
        tot += ch / sc; null += np.sum((b - np.mean(b)) ** 2) / sc
    summ['host_chi2_scales'] = scales
    cand['chi2'] = tot; cand['dchi2_vs_best'] = cand.chi2 - cand.chi2.min(); cand['dchi2_vs_nodip'] = null - cand.chi2
    cand['source_id'] = cand.source_id.astype('int64').astype(str)
    hs = cand.sort_values('chi2')[['source_id', 'phot_g_mean_mag', 'dG', 'bp_rp', 'sep', 'pa', 'chi2', 'dchi2_vs_best', 'dchi2_vs_nodip']]
    hs.to_csv(os.path.join(wdir(tic), f'hostfit_{tag}.csv'), index=False)
    tid = str(int(st['inputs']['gaia_dr3'])); trow = hs[hs.source_id == tid]
    best = hs.iloc[0]; summ['best_host'] = dict(source_id=best.source_id, G=float(best.phot_g_mean_mag), sep=float(best.sep), is_target=bool(best.source_id == tid))
    summ['target_dchi2_vs_best'] = float(trow.dchi2_vs_best.iloc[0]) if len(trow) else None
    oth = hs[hs.source_id != tid]; summ['next_best_other'] = dict(source_id=oth.iloc[0].source_id, G=float(oth.iloc[0].phot_g_mean_mag), sep=float(oth.iloc[0].sep), dchi2_vs_best=float(oth.iloc[0].dchi2_vs_best))
    summ['dip_detected_dchi2'] = float(hs.dchi2_vs_nodip.max())
    # stars not excluded at dchi2 > 9 (other than target)
    summ['not_excluded_dchi2_lt9'] = oth[oth.dchi2_vs_best < 9][['source_id', 'phot_g_mean_mag', 'sep']].to_dict('records')
    print(hs.head(8).to_string())
print(json.dumps(summ, default=str))
save(tic, f'pix_{tag}.json', dict(summary=summ, sectors=res))
