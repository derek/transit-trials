"""Direct fold at Gaia's period and simple ratios: best box depth over phase (duration = Gaia's, hours) and its
signal-to-noise (depth / (point scatter / sqrt(points in box))), real vs upside-down. Ratios 1/3,1/2,2/3,1,3/2,2,3."""
import json, sys, numpy as np, pandas as pd
sys.path.insert(0, 'scripts')
from transit import periodic, data
import s02_search as S
s = pd.read_csv('data/sample.csv'); out = []
for r in s.itertuples():
    try: L, src = S.load(int(r.tic))
    except data.Unavailable: print('UNMEASURED no SPOC/QLP', r.gaia_candidate_id); continue
    st = data.star(int(r.tic), gaia=False)
    for inv in (False, True):
        t, f, sd, info = periodic.prep(L, invert=inv, star=st)
        sig = np.std(f) if sd is None or not np.isscalar(sd) else sd
        for k in (1/3, 1/2, 2/3, 1, 1.5, 2, 3):
            P = r.transit_period * k; D = r.transit_duration  # Gaia duration in days
            ph = ((t / P) % 1.0); nb = int(max(20, min(400, P / (D / 3))))
            best = (0, 0, 0)
            for c in np.linspace(0, 1, nb, endpoint=False):
                d = np.abs(((ph - c + 0.5) % 1.0) - 0.5) * P < D / 2
                n = int(d.sum())
                if n < 10: continue
                dep = (1 - np.median(f[d])) if np.nanmedian(f) > 0.5 else -np.median(f[d])
                snr = dep / (np.std(f[~d]) / np.sqrt(n))
                if snr > best[0]: best = (snr, dep, n)
            out.append(dict(tic=int(r.tic), gaia=r.gaia_candidate_id, inverted=inv, ratio=round(k, 3), P=P, snr=best[0], depth_ppm=best[1]*1e6, n_in=best[2], n_pts=len(t), source=src))
    print(r.gaia_candidate_id, flush=True)
pd.DataFrame(out).to_csv('data/fold.csv', index=False)
