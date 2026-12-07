"""B28d direct fold. For each star: at Gaia's period and 1/2, 2, 3/2 times it, the best box (width = Gaia's duration)
depth over phase and its signal-to-noise (depth / (scatter/sqrt(n in box))), real and upside down. At Gaia's period also:
odd vs even depth at the best phase, and depth half a cycle away (secondary). 'Period doubling check' = fold at 2P."""
import json, sys, numpy as np, pandas as pd
sys.path.insert(0, 'scripts')
from transit import periodic, data
import s02_search as S
def box(t, f, P, D, nb=None):
    ph = (t / P) % 1.0; nb = nb or int(max(20, min(2000, P / (D / 3)))); best = (0, 0, 0, 0)
    for c in np.linspace(0, 1, nb, endpoint=False):
        d = np.abs(((ph - c + 0.5) % 1.0) - 0.5) * P < D / 2; n = int(d.sum())
        if n < 8: continue
        dep = 1 - np.median(f[d]); snr = dep / (np.std(f[~d]) / np.sqrt(n))
        if snr > best[0]: best = (snr, dep, n, c)
    return best
def depth_at(t, f, P, D, c, sel=None):
    ph = (t / P) % 1.0; d = np.abs(((ph - c + 0.5) % 1.0) - 0.5) * P < D / 2
    if sel is not None: d &= sel
    n = int(d.sum())
    if n < 5: return None, None, n
    e = np.std(f[~d]) / np.sqrt(n); return 1 - np.median(f[d]), e, n
s = pd.read_csv('data/sample.csv'); out = []
for r in s.itertuples():
    L, src = S.load(int(r.tic)); st = data.star(int(r.tic), gaia=False)
    for inv in (False, True):
        t, f, sd, info = periodic.prep(L, invert=inv, star=st)
        for k in (1, 1/2, 1/3, 1/4, 1/5, 1/6):
            P = r.transit_period * k; D = r.transit_duration
            snr, dep, n, c = box(t, f, P, D)
            row = dict(tic=int(r.tic), gaia=r.gaia_candidate_id, inverted=inv, ratio=k, P=P, snr=snr, depth_ppm=dep*1e6, n_in=n, n_pts=len(t), source=src, n_cycles_span=float((t.max()-t.min())/P), n_cycles_hit=int(len(np.unique(np.floor(t/P)))))
            if False:
                cyc = np.floor((t - c * P) / P + 0.5).astype(int) % 2
                for nm, sel in (('odd', cyc == 1), ('even', cyc == 0)):
                    d_, e_, n_ = depth_at(t, f, P, D, c, sel); row[nm+'_ppm'] = None if d_ is None else d_*1e6; row[nm+'_err_ppm'] = None if e_ is None else e_*1e6
                d_, e_, n_ = depth_at(t, f, P, D, (c + 0.5) % 1); row['sec_ppm'] = None if d_ is None else d_*1e6; row['sec_err_ppm'] = None if e_ is None else e_*1e6
            out.append(row)
    print(r.gaia_candidate_id, flush=True)
pd.DataFrame(out).to_csv('data/fold.csv', index=False)
