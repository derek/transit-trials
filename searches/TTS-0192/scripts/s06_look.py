"""Look at each single event: distance to its sector's edges and gaps, binned flux (ppm, 6 h bins) across +-1.5 d, sector id of the event."""
import sys, numpy as np, pandas as pd
sys.path.insert(0, 'scripts')
from transit import periodic, data
import s02_search as S
ev = pd.read_csv('data/events.csv'); ev = ev[(~ev.inverted) & (ev.snr > 3)]
for r in ev.itertuples():
    L, src = S.load(int(r.tic)); st = data.star(int(r.tic), gaia=False)
    t, f, sd, info = periodic.prep(L, invert=False, star=st)
    g = np.where(np.diff(t) > 0.5)[0]; edges = np.r_[t[0], t[g], t[g+1], t[-1]]
    near = np.min(np.abs(edges - r.t_mid))
    m = np.abs(t - r.t_mid) < 1.5; b = np.arange(-1.5, 1.51, 0.25); idx = np.digitize(t[m] - r.t_mid, b) - 1
    prof = [np.median(f[m][idx == i]) if (idx == i).sum() > 2 else np.nan for i in range(len(b) - 1)]
    print(r.gaia, src, 'event t=%.2f depth=%.0f ppm snr=%.1f; nearest data gap/edge %.2f d' % (r.t_mid, r.depth_ppm, r.snr, near))
    print('  ', ' '.join('%+.0f' % ((x - 1) * 1e6) if x == x else ' --' for x in prof))
