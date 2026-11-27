"""Stars with no SPOC or QLP light curve: make one from TESS full-frame-image cutouts (TESScut via
lccache), then run the same toolkit search (real + upside-down) and the Gaia-period check.
Simple photometry: 3x3 pixels around the brightest pixel within 1 px of the cutout centre; background =
median of the faintest half of pixels more than 4 px from the centre, per cadence; quality == 0;
each sector divided by its median. Background-subtracted flux is not corrected for crowding.
   python3 scripts/s05_tesscut.py TIC [TIC ...]  -> data/run_tesscut/*.jsonl, data/tesscut_lc_<tic>.npz"""
import sys, os, json
sys.path.insert(0, '/home/user/transit-trial/tools'); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, pandas as pd
from astropy.io import fits
from transit import data, periodic
from transit.outcome import jsonable
import s04_gaia_period as g4

def photometry(tic):
    cuts = data.lc.tesscut(int(tic), size=15)
    T, F, E, Q, B, X, Y, S = [], [], [], [], [], [], [], []
    for s, p in sorted(cuts.items()):
        with fits.open(p) as h:
            d = h[1].data
            t = d['TIME']; fl = d['FLUX'].astype(float); q = d['QUALITY']
        n = fl.shape[1]; c = n // 2
        yy, xx = np.mgrid[:n, :n]
        med = np.nanmedian(fl, axis=0)
        sub = med[c - 1:c + 2, c - 1:c + 2]
        j = np.unravel_index(np.nanargmax(sub), sub.shape); cy, cx = c - 1 + j[0], c - 1 + j[1]
        ap = (abs(yy - cy) <= 1) & (abs(xx - cx) <= 1)
        far = np.hypot(yy - c, xx - c) > 4
        bkpix = far & (med <= np.nanmedian(med[far]))
        bk = np.nanmedian(fl[:, bkpix], axis=1)
        f = np.nansum(fl[:, ap], axis=1) - bk * ap.sum()
        w = np.clip(fl[:, ap] - bk[:, None], 0, None); ws = w.sum(1)
        cxs = (w * xx[ap]).sum(1) / ws; cys = (w * yy[ap]).sum(1) / ws
        T.append(t); F.append(f); E.append(np.sqrt(np.abs(f)) + 1); Q.append(q); B.append(bk)
        X.append(cxs); Y.append(cys); S.append(np.full(len(t), s))
    if not T:
        raise data.Unavailable('no TESScut cutouts')
    class _B(dict):
        meta = {}
    b = _B(time=np.concatenate(T), sector=np.concatenate(S), pdcsap_flux=np.concatenate(F),
           pdcsap_flux_err=np.concatenate(E), quality=np.concatenate(Q), sap_bkg=np.concatenate(B),
           mom_centr1=np.concatenate(X), mom_centr2=np.concatenate(Y))
    return data.from_bundle(b)

if __name__ == '__main__':
    os.makedirs('data/run_tesscut', exist_ok=True)
    U = pd.read_csv('data/unlisted.csv').set_index('ID')
    for tic in map(int, sys.argv[1:]):
        L = photometry(tic)
        np.savez_compressed(f'data/run_tesscut/lc_{tic}.npz', **{k: v for k, v in L.items()})
        st = data.star(tic, gaia=False)
        for inv, name in ((False, 'search'), (True, 'search_inv')):
            r = periodic.search(L, st, invert=inv); r['tic'] = tic
            open(f'data/run_tesscut/{name}_0.jsonl', 'a').write(json.dumps(jsonable(r)) + '\n')
        data.load = lambda t, *a, **k: L          # gaia-period check on this light curve
        g4.load = lambda t: (L, 'tesscut')
        row = dict(U.loc[tic]); row['ID'] = tic
        out = g4.one(row)
        open('data/run_tesscut/gaia_period.jsonl', 'a').write(json.dumps(jsonable(out)) + '\n')
        print(tic, {k: out.get(k) for k in ('gaia_depth_ppm', 'depth_ppm', 'depth_err_ppm', 'snr', 'null_snr')}, flush=True)
