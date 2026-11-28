"""TOI-2091.01 (TIC 219778329, 177.22 d, 294 ppm in the TOI list): measure the dip at every predicted transit
covered by the TESS-SPOC light curve, on the same prepared (detrended) light curve the search uses.
  python3 toi2091_check.py OUT.json
Depth = median of the out-of-transit flux within 2 d minus the mean in-transit flux; error = scatter / sqrt(n).
Also the best dip within +-1.5 d of each prediction (the ephemeris is known to +-0.1 d after 10 orbits)."""
import sys, os, json, numpy as np, pandas as pd
sys.path.insert(0, os.environ['TT_TOOLS'])
sys.path.insert(0,'/mnt/project-files/shared-data'); import lccache as lc
from transit import data, periodic
toi = lc.toi_table(); r = toi[toi.TOI == 2091.01].iloc[0]
P, t0, D = float(r['Period (days)']), float(r['Epoch (BJD)']) - 2457000, float(r['Duration (hours)']) / 24
L = data.load(219778329); st = data.star(219778329, gaia=False)
tt, f = periodic.prep(L, star=st)[:2]
rows = []
for k in range(int((tt.min() - t0) / P) - 1, int((tt.max() - t0) / P) + 2):
    tc = t0 + k * P
    def meas(c):
        m = np.abs(tt - c) < D / 2; o = (np.abs(tt - c) < 2) & ~(np.abs(tt - c) < D)
        if m.sum() < 6 or o.sum() < 20: return None
        return float(np.median(f[o]) - np.mean(f[m])), float(np.std(f[o]) / np.sqrt(m.sum()))
    a = meas(tc)
    if a is None: continue
    best = max(((d / e, dt, d) for dt in np.arange(-1.5, 1.5, 0.02) for d, e in [meas(tc + dt) or (0, 1)]), key=lambda x: x[0])
    rows.append(dict(epoch=k, t_pred_btjd=round(tc, 3), depth_ppm=round(a[0] * 1e6), err_ppm=round(a[1] * 1e6),
                     best_snr_within_1p5d=round(best[0], 1), best_dt_d=round(best[1], 2), best_depth_ppm=round(best[2] * 1e6)))
out = dict(toi='2091.01', tic=219778329, P=P, P_err=float(r['Period (days) err']), t0_btjd=t0, dur_h=D * 24,
           toi_depth_ppm=float(r['Depth (ppm)']), toi_sectors=r['Sectors'], toi_list_fetched_utc=toi.attrs.get('fetched_utc'),
           sectors_in_lc=sorted(set(int(s) for s in L['s'])), transits=rows)
json.dump(out, open(sys.argv[1], 'w'), indent=1, default=str); print(json.dumps(rows, indent=0))
