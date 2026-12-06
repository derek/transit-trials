"""Added in TTS-0208. Depth versus aperture size in our own TESScut photometry: if a dip comes from the target but is
diluted by a brighter neighbour's light, a smaller aperture on the target gives a deeper dip; if the dip is on the
neighbour, the depth grows toward the neighbour. Apertures: 1 px (target pixel), 3x3 (the search's), 5x5, and 1 px on the
brightest pixel of the cutout. Fold at the search's P, t0, duration (data/gates_v10.json). Measures only; no gate.
Usage: s12_aperture.py TIC [TIC ...] -> data/aperture_TIC.json"""
import sys, json, numpy as np
sys.path.insert(0, 'scripts')
import lccache as lc
from astropy.io import fits
G = json.load(open('data/gates_v10.json')); SEC = json.load(open('data/tesscut_sectors.json'))
def depth(t, f, P, t0, dur):
    ok = np.isfinite(f) & np.isfinite(t); t, f = t[ok], f[ok]
    ph = ((t - t0) / P + 0.5) % 1 - 0.5
    inn = np.abs(ph * P) < dur / 2 * 0.8; out = np.abs(ph * P) > dur
    if inn.sum() < 10: return None, None
    # per-sector normalisation is done by the caller; simple median depth and its error
    d = 1 - np.median(f[inn]) / np.median(f[out])
    e = 1.2533 * np.std(f[out] / np.median(f[out])) / np.sqrt(inn.sum())
    return float(d), float(e)
for tic in map(int, sys.argv[1:]):
    pk = [x for x in G if x['tic'] == tic and not x['invert']][0]['peak']
    cuts = lc.tesscut(tic, sectors=SEC[str(tic)], size=15, workers=3)
    res = {}
    for name in ('1px_target', '3x3_target', '5x5_target', '1px_brightest'):
        T, F = [], []
        for s, p in sorted(cuts.items()):
            with fits.open(p) as h:
                d = h[1].data; t = np.asarray(d['TIME'], float); fl = np.asarray(d['FLUX'], float); q = np.asarray(d['QUALITY'])
            n = fl.shape[1]; c = n // 2; yy, xx = np.mgrid[:n, :n]; med = np.nanmedian(fl, axis=0)
            sub = med[c-1:c+2, c-1:c+2]; j = np.unravel_index(np.nanargmax(sub), sub.shape); cy, cx = c-1+j[0], c-1+j[1]
            far = np.hypot(yy-c, xx-c) > 4; bkpix = far & (med <= np.nanmedian(med[far])); bk = np.nanmedian(fl[:, bkpix], axis=1)
            if name == '1px_brightest': by, bx = np.unravel_index(np.nanargmax(med), med.shape); ap = (yy == by) & (xx == bx)
            else: r = {'1px_target': 0, '3x3_target': 1, '5x5_target': 2}[name]; ap = (abs(yy-cy) <= r) & (abs(xx-cx) <= r)
            f = np.nansum(fl[:, ap], axis=1) - bk * ap.sum(); good = (q == 0) & np.isfinite(f) & (f > 0)
            f = f[good] / np.nanmedian(f[good]); T.append(t[good]); F.append(f)
            if name == '1px_brightest': res.setdefault('brightest_pixel_offset_px', {})[int(s)] = [int(by-cy), int(bx-cx)]
        dd, ee = depth(np.concatenate(T), np.concatenate(F), pk['P'], pk['t0'], pk['dur'])
        res[name] = dict(depth_ppm=None if dd is None else round(dd*1e6), err_ppm=None if ee is None else round(ee*1e6))
        print(tic, name, res[name], flush=True)
    print(tic, 'brightest pixel offset from target pixel (dy, dx) per sector', res.get('brightest_pixel_offset_px'))
    json.dump(dict(tic=tic, P=pk['P'], t0=pk['t0'], dur=pk['dur'], **res), open(f'data/aperture_{tic}.json', 'w'), indent=1)
