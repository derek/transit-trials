"""Per-event view at Gaia's own period (k=1): best phase from the box fold, then each cycle's in-box depth, points and time, real
and upside down. Shows whether the fold signal-to-noise comes from several separate events or from one stretch of data."""
import sys, numpy as np, pandas as pd
sys.path.insert(0, 'scripts')
from transit import periodic, data
import s02_search as S
def box(t, f, P, D):
    ph = (t / P) % 1.0; nb = int(max(20, min(2000, P / (D / 3)))); best = (0, 0, 0, 0)
    for c in np.linspace(0, 1, nb, endpoint=False):
        d = np.abs(((ph - c + 0.5) % 1.0) - 0.5) * P < D / 2; n = int(d.sum())
        if n < 8: continue
        dep = 1 - np.median(f[d]); snr = dep / (np.std(f[~d]) / np.sqrt(n))
        if snr > best[0]: best = (snr, dep, n, c)
    return best
s = pd.read_csv('data/sample.csv'); rows = []
for r in s.itertuples():
    L, src = S.load(int(r.tic)); st = data.star(int(r.tic), gaia=False)
    for inv in (False, True):
        t, f, sd, info = periodic.prep(L, invert=inv, star=st)
        P, D = r.transit_period, r.transit_duration
        snr, dep, n, c = box(t, f, P, D)
        ph = (t / P) % 1.0; ins = np.abs(((ph - c + 0.5) % 1.0) - 0.5) * P < D / 2
        cyc = np.floor((t - c * P) / P + 0.5).astype(int); sig = np.std(f[~ins])
        for k in np.unique(cyc[ins]):
            m = ins & (cyc == k)
            rows.append(dict(gaia=r.gaia_candidate_id, tic=int(r.tic), inverted=inv, P=P, cycle=int(k), t_mid=float(np.mean(t[m])), n=int(m.sum()),
                             depth_ppm=(1 - float(np.median(f[m]))) * 1e6, snr=(1 - float(np.median(f[m]))) / (sig / np.sqrt(m.sum())), fold_snr=snr))
pd.DataFrame(rows).to_csv('data/events.csv', index=False)
