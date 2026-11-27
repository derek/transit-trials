"""Step 2 (TESScut version): stars with no QLP or TESS-SPOC light curve. Download 15x15-pixel full-frame cutouts
(sectors 27+, 10-min and 200-s cadence only, the sector list from s01b in slice 1) through the shared cache
(lccache.tesscut; files stay on this machine's ~/.cache/lccache) and make simple aperture photometry, the same
recipe as searches/gaia-transit-candidates-2026-11-27/scripts/s05_tesscut.py: 3x3 pixels around the brightest pixel
within 1 px of the cutout centre; background = median of the faintest half of the pixels more than 4 px from the
centre, per cadence; also flux-weighted centroids. Not corrected for crowding (a 21" pixel holds neighbours).
Output: results/lc/<tic>.npz (time, flux, quality, sector, bkg, cx, cy), results/fetch_log.jsonl.
   python3 s02_tesscut.py sample.csv"""
import sys, os, json, time, numpy as np, pandas as pd
sys.path.insert(0, '/mnt/project-files/shared-data'); import lccache as lc
lc._usage[lc.ROOT] = [0, 1e18]   # skip the whole-shared-folder size walk (see slice 1 s02_fetch.py)
from astropy.io import fits
from concurrent.futures import ThreadPoolExecutor, as_completed

def phot(path):
    with fits.open(path) as h:
        d = h[1].data
        t = np.asarray(d['TIME'], float); fl = np.asarray(d['FLUX'], float); q = np.asarray(d['QUALITY'])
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
    with np.errstate(all='ignore'):
        cxs = (w * xx[ap]).sum(1) / ws; cys = (w * yy[ap]).sum(1) / ws
    return t, f, q, bk, cxs, cys

def one(tic, secs):
    try:
        cuts = lc.tesscut(tic, sectors=secs, size=15, workers=3)
    except Exception as e:
        return dict(tic=tic, err=repr(e)[:300])
    if not cuts:
        return dict(tic=tic, err='no cutouts', none=secs)
    T, F, Q, S, B, X, Y = [], [], [], [], [], [], []
    for s, p in sorted(cuts.items()):
        try:
            t, f, q, bk, cx, cy = phot(p)
        except Exception as e:
            continue
        T.append(t); F.append(f); Q.append(q); S.append(np.full(len(t), s)); B.append(bk); X.append(cx); Y.append(cy)
    if not T:
        return dict(tic=tic, err='photometry failed')
    np.savez_compressed(f'results/lc/{tic}.npz', time=np.concatenate(T), flux=np.concatenate(F),
                        quality=np.concatenate(Q), sector=np.concatenate(S), bkg=np.concatenate(B),
                        cx=np.concatenate(X), cy=np.concatenate(Y))
    return dict(tic=tic, ok=sorted(cuts), none=sorted(set(secs) - set(cuts)))

if __name__ == '__main__':
    os.makedirs('results/lc', exist_ok=True)
    m = pd.read_csv(sys.argv[1])
    jobs = [(int(r.tic), [int(s) for s in str(r.sectors).split(',')]) for r in m.itertuples()]
    out = open('results/fetch_log.jsonl', 'a'); t0 = time.time(); n = 0
    with ThreadPoolExecutor(int(os.environ.get('NTHREAD', 6))) as ex:
        for fu in as_completed([ex.submit(one, *j) for j in jobs]):
            out.write(json.dumps(fu.result(), default=int) + '\n'); out.flush(); n += 1
            if n % 10 == 0: print(n, round(time.time() - t0), flush=True)
    lc.flush_index(); print('done', time.time() - t0, flush=True)
