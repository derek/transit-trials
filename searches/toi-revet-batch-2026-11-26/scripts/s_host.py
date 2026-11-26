# Host fit from the saved difference-image stacks of s_pix.py (stack_<tag>.pkl), v3:
# model = one PSF at a Gaia star's position + a background plane (1, x, y) in each sector; pixels within 4 px (84")
# of the target; each sector's chi2 divided by the best model's reduced chi2 (floored at 1). The "no dip" model is the
# plane alone. Why the plane: scattered-light gradients at the in-transit times (seen in sectors 1 and 32 of TIC 177037840)
# made a fake dip injected on the target come back on a faint star 19" away. usage: s_host.py <TIC> <tag>
import sys, pickle, numpy as np, pandas as pd
from common import *
from astropy.wcs import WCS; from astropy.io.fits import Header
from astropy.coordinates import SkyCoord; import astropy.units as u
tic = int(sys.argv[1]); tag = sys.argv[2]; st = load(tic, 'star.json'); P = load(tic, f'pix_{tag}.json')
S = pickle.load(open(os.path.join(wdir(tic), f'stack_{tag}.pkl'), 'rb')); res = {r['sector']: r for r in P['sectors']}
used = set(P['summary'].get('sectors_used', [])) - {int(x) for x in os.environ.get('HOST_EXCLUDE', '').split(',') if x}
SFX = ('_ex' + os.environ['HOST_EXCLUDE'].replace(',', '-')) if os.environ.get('HOST_EXCLUDE') else ''
RA, DE = st['gaia']['ra'], st['gaia']['dec']
gc = lc.gaia_cone(ra=RA, dec=DE, radius_arcsec=120).copy(); gc['sep'] = gc['sep_arcsec']; gc['dG'] = gc['phot_g_mean_mag'] - st['inputs']['G']
cand = gc[gc.sep < 100].copy().reset_index(drop=True); tid = str(int(st['inputs']['gaia_dr3']))
def psf(xx, yy, x0, y0, s): return np.exp(-((xx - x0) ** 2 + (yy - y0) ** 2) / (2 * s * s))
tot = np.zeros(len(cand)); null = 0.0; scales = {}; per_sector_det = {}
for sec, Dimg, E, O, px, py, ox, oy, yr, wh in S:
    if sec not in used: continue
    w = WCS(Header.fromstring(wh)); s = res[sec]['psf_sigma']; yy, xx = np.mgrid[:O.shape[0], :O.shape[1]]; dt = yr - 2016
    win = (np.hypot(xx - ox, yy - oy) <= 4.0) & (E < 1e29); b = (Dimg / E)[win]; e = E[win]
    base = np.vstack([np.ones(win.sum()), (xx - ox)[win], (yy - oy)[win]]).T / e[:, None]
    a0, *_ = np.linalg.lstsq(base, b, rcond=None); c0 = np.sum((b - base @ a0) ** 2)
    ch = np.zeros(len(cand))
    for i, rr in cand.iterrows():
        c = SkyCoord((rr.ra + np.nan_to_num(rr.pmra) * dt / 3.6e6 / np.cos(np.radians(rr.dec))) * u.deg, (rr.dec + np.nan_to_num(rr.pmdec) * dt / 3.6e6) * u.deg)
        X, Y = [float(v) for v in w.world_to_pixel(c)]; X += ox - px; Y += oy - py
        M = np.hstack([(psf(xx, yy, X, Y, s)[win] / e)[:, None], base]); aa, *_ = np.linalg.lstsq(M, b, rcond=None); ch[i] = np.sum((b - M @ aa) ** 2)
    sc = max(1.0, ch.min() / (win.sum() - 4)); scales[int(sec)] = round(sc, 2)
    tot += ch / sc; null += c0 / sc; per_sector_det[int(sec)] = round(float((c0 - ch.min()) / sc), 1)
cand['chi2'] = tot; cand['dchi2_vs_best'] = cand.chi2 - cand.chi2.min(); cand['dchi2_vs_nodip'] = null - cand.chi2
cand['source_id'] = cand.source_id.astype('int64').astype(str)
hs = cand.sort_values('chi2')[['source_id', 'phot_g_mean_mag', 'dG', 'bp_rp', 'sep', 'chi2', 'dchi2_vs_best', 'dchi2_vs_nodip']]
hs.to_csv(os.path.join(wdir(tic), f'hostfit3_{tag}{SFX}.csv'), index=False)
best = hs.iloc[0]; trow = hs[hs.source_id == tid]; oth = hs[hs.source_id != tid]
out = dict(tag=tag, excluded_sectors=os.environ.get('HOST_EXCLUDE', ''), version='host v3 (plane background, 4 px window, per-sector chi2 rescale)', sectors=sorted(int(x) for x in scales), scales=scales, per_sector_det=per_sector_det,
           best=dict(source_id=best.source_id, G=float(best.phot_g_mean_mag), sep=float(best.sep), is_target=bool(best.source_id == tid)),
           target_dchi2_vs_best=float(trow.dchi2_vs_best.iloc[0]), target_dchi2_vs_nodip=float(trow.dchi2_vs_nodip.iloc[0]),
           next_other=dict(source_id=oth.iloc[0].source_id, G=float(oth.iloc[0].phot_g_mean_mag), sep=float(oth.iloc[0].sep), dchi2_vs_best=float(oth.iloc[0].dchi2_vs_best)),
           not_excluded_dchi2_lt9=oth[oth.dchi2_vs_best < 9][['source_id', 'phot_g_mean_mag', 'sep']].to_dict('records'))
print(tic, tag, 'best', out['best'], 'tgt d%.1f det %.1f' % (out['target_dchi2_vs_best'], out['target_dchi2_vs_nodip']), 'next', out['next_other'], 'notexcl', [(round(x['phot_g_mean_mag'], 1), round(x['sep'], 1)) for x in out['not_excluded_dchi2_lt9']][:4])
save(tic, f'host3_{tag}{SFX}.json', out)
