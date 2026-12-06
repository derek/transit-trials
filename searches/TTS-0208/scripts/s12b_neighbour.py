"""Added in TTS-0208. Same fold as s12_aperture.py, with 1 px and 3x3 apertures placed by the cutout's WCS on the target
and on a named neighbour (TIC 8.2 position), plus the dimming in absolute flux (e-/s) per aperture. Measures only.
Usage: s12b_neighbour.py TIC NEIGHBOUR_RA NEIGHBOUR_DEC -> data/neighbour_TIC.json"""
import sys, json, numpy as np, pandas as pd
sys.path.insert(0, 'scripts')
import lccache as lc
from astropy.io import fits
from astropy.wcs import WCS
tic = int(sys.argv[1]); nra, ndec = float(sys.argv[2]), float(sys.argv[3])
s = pd.read_csv('data/sample.csv').set_index('tic').loc[tic]
G = json.load(open('data/gates_v10.json')); SEC = json.load(open('data/tesscut_sectors.json'))
pk = [x for x in G if x['tic'] == tic and not x['invert']][0]['peak']; P, t0, dur = pk['P'], pk['t0'], pk['dur']
cuts = lc.tesscut(tic, sectors=SEC[str(tic)], size=15, workers=3)
out = {}
for where, (ra, dec) in (('target', (s.ra, s.dec)), ('neighbour', (nra, ndec))):
    for r in (0, 1):
        D, E, A = [], [], []
        for sec, p in sorted(cuts.items()):
            with fits.open(p) as h:
                d = h[1].data; w = WCS(h[2].header)
                t = np.asarray(d['TIME'], float); fl = np.asarray(d['FLUX'], float); q = np.asarray(d['QUALITY'])
            x, y = w.all_world2pix([[ra, dec]], 0)[0]; ix, iy = int(round(x)), int(round(y))
            n = fl.shape[1]; c = n // 2; yy, xx = np.mgrid[:n, :n]; med = np.nanmedian(fl, axis=0)
            far = np.hypot(yy-c, xx-c) > 4; bkpix = far & (med <= np.nanmedian(med[far])); bk = np.nanmedian(fl[:, bkpix], axis=1)
            ap = (abs(yy-iy) <= r) & (abs(xx-ix) <= r)
            f = np.nansum(fl[:, ap], axis=1) - bk * ap.sum(); g = (q == 0) & np.isfinite(f) & np.isfinite(t)
            t, f = t[g], f[g]; ph = ((t - t0) / P + 0.5) % 1 - 0.5
            inn = np.abs(ph * P) < dur / 2 * 0.8; o = np.abs(ph * P) > dur
            dF = np.median(f[o]) - np.median(f[inn]); eF = 1.2533 * np.std(f[o]) / np.sqrt(inn.sum())
            D.append(dF); E.append(eF); A.append(np.median(f[o]))
        D, E, A = map(np.array, (D, E, A)); wgt = 1 / E**2
        dF = float((D * wgt).sum() / wgt.sum()); eF = float(wgt.sum() ** -0.5)
        out[f'{where}_{"1px" if r == 0 else "3x3"}'] = dict(dimming_e_per_s=round(dF, 2), err=round(eF, 2), flux=round(float(A.mean()), 1),
                                                           depth_ppm=round(1e6 * dF / A.mean()), sigma=round(dF / eF, 1))
        print(tic, where, r, out[f'{where}_{"1px" if r == 0 else "3x3"}'], flush=True)
json.dump(dict(tic=tic, neighbour=[nra, ndec], P=P, t0=t0, dur=dur, **out), open(f'data/neighbour_{tic}.json', 'w'), indent=1)
