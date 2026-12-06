"""B26 step 1: TESScut full-frame light curves for stars with neither a TESS-SPOC nor a QLP light curve.
15x15 px cutouts through lccache.tesscut; 3x3 px aperture on the brightest central pixel; background = median of the
faintest far pixels per cadence (recipe of TTS-0052 s02). Not corrected for crowding. Output data/tesscut_lc/<tic>.npz."""
import sys, os, json, time, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lccache as lc
# (TTS-0179 bypassed an old lccache size counter here; not present in DIPLO 0.8.0)
from astropy.io import fits
from concurrent.futures import ThreadPoolExecutor

def phot(path):
    with fits.open(path) as h:
        d = h[1].data
        t = np.asarray(d['TIME'], float); fl = np.asarray(d['FLUX'], float); q = np.asarray(d['QUALITY'])
    n = fl.shape[1]; c = n // 2
    yy, xx = np.mgrid[:n, :n]
    med = np.nanmedian(fl, axis=0)
    sub = med[c-1:c+2, c-1:c+2]
    j = np.unravel_index(np.nanargmax(sub), sub.shape); cy, cx = c-1+j[0], c-1+j[1]
    ap = (abs(yy-cy) <= 1) & (abs(xx-cx) <= 1)
    far = np.hypot(yy-c, xx-c) > 4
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
    if not cuts: return dict(tic=tic, err='no cutouts', asked=secs)
    T, F, Q, S, B, X, Y = [], [], [], [], [], [], []
    for s, p in sorted(cuts.items()):
        try: t, f, q, bk, cx, cy = phot(p)
        except Exception: continue
        T.append(t); F.append(f); Q.append(q); S.append(np.full(len(t), s)); B.append(bk); X.append(cx); Y.append(cy)
    if not T: return dict(tic=tic, err='photometry failed')
    np.savez_compressed(f'data/tesscut_lc/{tic}.npz', time=np.concatenate(T), flux=np.concatenate(F), quality=np.concatenate(Q),
                        sector=np.concatenate(S), bkg=np.concatenate(B), cx=np.concatenate(X), cy=np.concatenate(Y))
    return dict(tic=tic, ok=sorted(cuts), missing=sorted(set(secs) - set(cuts)))

if __name__ == '__main__':
    os.makedirs('data/tesscut_lc', exist_ok=True)
    SEC = json.load(open('data/tesscut_sectors.json'))
    jobs = [(int(t), s) for t, s in SEC.items() if isinstance(s, list) and s]
    out = open('logs/tesscut_fetch.jsonl', 'a'); t0 = time.time()
    with ThreadPoolExecutor(int(os.environ.get('NTHREAD', 5))) as ex:
        futs = [ex.submit(one, t, s) for t, s in jobs]
        for f in futs:
            r = f.result(); out.write(json.dumps(r) + '\n'); out.flush()
            print(r.get('tic'), r.get('err') or len(r['ok']), round(time.time()-t0), flush=True)
