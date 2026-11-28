# Fixed-period noise test (tools/transit/prereg.py, calibration/prereg_null_v1.yaml) on TIC 4206066, using only
# data taken after the author's public prediction (Zenodo 23175179, 6 Oct 2026 = BTJD 4319.5): Sector 110.
# Photometry as tcphot.py (circular aperture on TESScut, radius by lowest 1-hour scatter, both signals masked in the
# detrending). One clip for every point, real and flipped alike: 6 robust sigma both ways, no exception inside the
# predicted dips. When testing one signal, the other signal's dips are removed from the data first.
# usage (from this folder): python3 prereg_null.py -> ../data/prereg/prereg_null.json
import sys, os, json; sys.path.insert(0, '/mnt/project-files/shared-data'); sys.path.insert(0, '.')
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'tools'))
import numpy as np, lccache as lc
from astropy.io import fits; from astropy.wcs import WCS
from astropy.coordinates import SkyCoord; import astropy.units as u
from wotan import flatten
from cfg import STARS
from transit import prereg

TIC = 4206066; SECTORS = [110]; AFTER = 2461319.5 - 2457000; REC = 'doi:10.5281/zenodo.23175179'
sig = {k: STARS[k] for k in ('B', 'C')}


def near(t, s, w):
    x = (((t - s['T0']) / s['P'] + 0.5) % 1 - 0.5) * s['P']
    return np.abs(x) < w


def mask(t):
    m = np.zeros(len(t), bool)
    for s in sig.values():
        m |= near(t, s, 0.9 * s['dur'] + 0.02)
    return m


g = lc.gaia_for_tic(TIC)
RA, DE, PMRA, PMDE = float(g['ra']), float(g['dec']), float(g['pmra']), float(g['pmdec'])
T, Fl, info = [], [], {}
for sec, fn in sorted(lc.tesscut(TIC, size=15, sectors=SECTORS).items()):
    h = fits.open(fn); d = h[1].data; w = WCS(h[2].header)
    t = d['TIME']; F = d['FLUX'].astype(float)
    q = (d['QUALITY'] == 0) & np.isfinite(t) & np.all(np.isfinite(F), axis=(1, 2)); t, F = t[q], F[q]
    dt = (np.median(t) + 2457000 - 2457389.0) / 365.25
    c = SkyCoord((RA + PMRA * dt / 3.6e6 / np.cos(np.radians(DE))) * u.deg, (DE + PMDE * dt / 3.6e6) * u.deg)
    px, py = [float(v) for v in w.world_to_pixel(c)]
    yy, xx = np.mgrid[:F.shape[1], :F.shape[2]]; r = np.hypot(xx - px, yy - py)
    far = r > 4; med = np.median(F, 0); bpx = far & (med <= np.percentile(med[far], 40))
    bk = np.median(F[:, bpx], axis=1); best = None
    for rad in [1.0, 1.5, 2.0, 2.5, 3.0]:
        fl = (F[:, r <= rad] - bk[:, None]).sum(1); ff = fl / np.median(fl[fl > 0])
        tr = flatten(t, np.where(mask(t), np.nan, ff), method='biweight', window_length=0.5, return_trend=True, edge_cutoff=0)[1]
        ok = np.isfinite(tr); tr = np.where(ok, tr, np.interp(t, t[ok], tr[ok])); res = ff / tr
        cad = np.median(np.diff(t)); nb = max(1, int(round(1 / 24 / cad))); m_ = len(res) // nb * nb
        rb = res[:m_].reshape(-1, nb).mean(1); rb = rb[np.isfinite(rb)]; s1 = 1.4826 * np.median(np.abs(rb - np.median(rb)))
        if best is None or s1 < best[0]: best = (s1, rad, res)
    s1, rad, res = best
    info[int(sec)] = dict(radius_px=rad, hour_scatter_ppm=float(s1 * 1e6), n=int(len(t)), t_min=float(t.min()), t_max=float(t.max()))
    T.append(t); Fl.append(res)
t = np.concatenate(T); f = np.concatenate(Fl)
sd = 1.4826 * np.median(np.abs(f - np.median(f))); keep = np.isfinite(f) & (np.abs(f - 1) < 6 * sd)
t, f = t[keep], f[keep]

out = dict(tic=TIC, record=REC, data_after_btjd=AFTER, sectors=info, clip='6 robust sigma both ways, all points',
           calibration='calibration/prereg_null_v1.yaml', results={})
for k, other in (('B', 'C'), ('C', 'B')):
    s, o = sig[k], sig[other]
    m = ~near(t, o, 1.5 * o['dur'])            # drop the other signal's dips from both copies
    ch = prereg.run(t[m], f[m], s['P'], s['T0'], s['dur'], AFTER, record=REC)
    out['results'][s['name']] = dict(ch.as_dict(), whole_range_null='see nullbase.json (fail: 18.8 / 19.9 vs 21.5)')
    print(s['name'], ch.outcome, ch.reason, flush=True)
here = os.path.dirname(os.path.abspath(__file__))
json.dump(out, open(os.path.join(here, '..', 'data', 'prereg', 'prereg_null.json'), 'w'), indent=1, default=str)
