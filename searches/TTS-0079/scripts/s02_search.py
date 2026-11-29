"""TTS-0079 step 2: remove each eclipsing pair's own eclipses, then search what is left for a second
set of eclipses at an unrelated period. Real and upside-down (null) runs use exactly the same steps:
the residual light curve is built the same way, and the toolkit's prep flips it for the null run."""
import sys, json, os, time, traceback
import numpy as np, pandas as pd
sys.path.insert(0, '/home/user/transit-trials/tools')
from transit import data, periodic
from transit.outcome import jsonable
from multiprocessing import Pool

_here = os.path.dirname(os.path.abspath(__file__))
_tp = os.path.join(_here, '..', 'data', 'targets.csv')      # in the repo; the run used a work folder copy
T = pd.read_csv(_tp if os.path.exists(_tp) else os.path.join(_here, 'targets.csv'))
BIN_MIN = 10.0  # phase-profile bin width in minutes
PMAX2 = 40.0    # second-pair periods searched 0.3-40 d (time box)

def ecl_windows(r):
    """Catalogue eclipse positions (phase) and widths; missing widths -> 0.06 phase."""
    w = []
    for pos, wid in ((r.prim_pos_pf, r.prim_width_pf), (r.sec_pos_pf, r.sec_width_pf),
                     (r.prim_pos_2g, r.prim_width_2g), (r.sec_pos_2g, r.sec_width_2g)):
        if np.isfinite(pos):
            w.append((pos % 1.0, wid if np.isfinite(wid) and wid > 0 else 0.06))
    if not w:
        w = [(0.0, 0.06), (0.5, 0.06)]
    return w

def residual(L, r):
    P, t0 = float(r.period), float(r.bjd0) if np.isfinite(r.bjd0) else 0.0
    g = data.good(L)
    t, f = L['t'], L['f'].copy()
    ph = ((t - t0) / P) % 1.0
    nb = int(np.clip(P * 1440 / BIN_MIN, 100, 5000))
    idx = np.minimum((ph * nb).astype(int), nb - 1)
    prof = np.full(nb, np.nan)
    gi = idx[g]; gf = f[g]
    order = np.argsort(gi); gi, gf = gi[order], gf[order]
    edges = np.searchsorted(gi, np.arange(nb + 1))
    for k in range(nb):
        a, b = edges[k], edges[k + 1]
        if b - a >= 3:
            prof[k] = np.median(gf[a:b])
    ok = np.isfinite(prof)
    if ok.sum() < 10:
        raise data.Unavailable('phase profile empty')
    xc = (np.arange(nb) + 0.5) / nb
    prof = np.interp(xc, xc[ok], prof[ok], period=1.0)
    model = np.interp(ph, xc, prof, period=1.0)
    f = f / model
    # drop the catalogue eclipse windows (1.5x the catalogue width): timing wobbles there would leave
    # residuals that are not a second pair of stars
    m = np.zeros(len(t), bool)
    for pos, wid in ecl_windows(r):
        d = np.abs(((ph - pos + 0.5) % 1.0) - 0.5)
        m |= d < 0.75 * wid
    f[m] = np.nan
    L2 = dict(L); L2['f'] = f
    return L2, float(m.mean())

def one(args):
    tic, invert = args
    r = T[T.tess_id == tic].iloc[0]
    try:
        L = data.load(int(tic))
        st = data.star(int(tic), gaia=False)
        L2, fmask = residual(L, r)
        res = periodic.search(L2, st, invert=invert, pmin=0.3, pmax=PMAX2, npeaks=6)
        res.update(tic=int(tic), invert=invert, P1=float(r.period), masked_frac=fmask)
        return res
    except data.Unavailable as e:
        return dict(tic=int(tic), invert=invert, error=f'unavailable: {e}')
    except Exception as e:
        return dict(tic=int(tic), invert=invert, error=f'{type(e).__name__}: {e}', tb=traceback.format_exc()[-600:])

if __name__ == '__main__':
    invert = sys.argv[1] == 'null'
    out = f'search_{sys.argv[1]}.jsonl'
    done = set()
    if os.path.exists(out):
        for l in open(out):
            done.add(json.loads(l)['tic'])
    todo = [(int(t), invert) for t in T.tess_id if int(t) not in done]
    t0 = time.time()
    with Pool(int(sys.argv[2]) if len(sys.argv) > 2 else 2) as p, open(out, 'a') as fh:
        for i, r in enumerate(p.imap_unordered(one, todo)):
            fh.write(json.dumps(jsonable(r)) + '\n'); fh.flush()
            if i % 20 == 0: print(i, len(todo), f'{time.time()-t0:.0f}s', flush=True)
    print('DONE', flush=True)
