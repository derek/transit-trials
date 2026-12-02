"""For every solution that fits the dip times (chi2 < 9.49) and the ground-based speed limit (K < 78 m/s):
(1) would the companion cross the star inside the TESS data if it orbited in the same plane, and how deep would its
dip be; (2) when do planet b's next dips come (TESS Sectors 120, 126, 127 and the next dates seen from the ground)."""
import json, sys, numpy as np, ttvfast
from ttvfast import models
sys.argv = [sys.argv[0], 'searches/TTS-0138/timing/data/times.json'] + sys.argv[1:]
import ttvgrid as g
which, MS = sys.argv[2], float(sys.argv[3])
G = json.load(open(f'searches/TTS-0155/data/grid_{which}_{MS}.json'))
import transit.data as _d
_L = _d.load(138588540); tdata = np.sort(np.asarray(_L['t'])[np.isfinite(np.asarray(_L['f'], float))])
RSTAR_RE = 0.7355 * 109.1
def radius_re(m):  # Chen & Kipping 2017 mean relation (rough)
    return np.where(m < 2.04, m ** 0.279, np.where(m < 132, 0.808 * m ** 0.589, 12.0))
def covered(tt, half=0.08):
    i = np.searchsorted(tdata, tt)
    return np.array([(i0 > 0 and i0 < len(tdata) and min(abs(tdata[i0] - x), abs(tdata[i0 - 1] - x)) < half) for x, i0 in zip(tt, i)])
ep, tc, er = g.load(which)
rng = np.random.default_rng(1); out = []
for b in G['bins']:
    good = [x for x in b['good'] if x[7] < 9.49]
    if not good: continue
    good = [good[i] for i in rng.permutation(len(good))[:40]]
    for x in good:
        lm, Pc, ec, wc, Mc, eb, wb, c2 = x; m = 10 ** lm
        K = 28.43 * (m * g.ME / g.MJ) * (Pc / 365.25) ** (-1 / 3) * MS ** (-2 / 3) / np.sqrt(1 - ec ** 2)
        if K >= 78: continue
        pl = [models.Planet(g.MB, g.PB, eb, 90., 0., wb, 0.), models.Planet(m * g.ME, Pc, ec, 90., 0., wc, Mc)]
        r = ttvfast.ttvfast(pl, MS, 1690.0, g.PB / 40, 4950.0)['positions']
        idx = np.asarray(r[0]); t = np.asarray(r[2]); tb = np.sort(t[(idx == 0) & (t > 0)]); tcc = np.sort(t[(idx == 1) & (t > 0)])
        n = np.arange(len(tb)); A = np.vstack([np.ones_like(n), n]).T
        ttv = tb - A @ np.linalg.lstsq(A, tb, rcond=None)[0]
        W = 1 / er ** 2; X = np.vstack([np.ones_like(ep), ep]).T.astype(float)
        nshort = int(np.sum(tb < 3400.0)); best = None
        for k0 in range(0, nshort - ep.max()):   # same epoch matching as the grid
            beta = np.linalg.solve(X.T @ (X * W[:, None]), X.T @ (W * (tc - ttv[k0 + ep])))
            pr = beta[0] + beta[1] * (n - k0) + ttv
            c_ = float(np.sum(W * (tc - pr[k0 + ep]) ** 2))
            if best is None or c_ < best[0]: best = (c_, k0, pr)
        chk, k0, pred = best
        cin = tcc[(tcc > tdata.min()) & (tcc < tdata.max())]
        ncov = int(covered(cin).sum())
        out.append(dict(Pc=Pc, m_earth=m, e_c=ec, K=K, chi2=chk, n_c_transits_in_data=ncov,
                        depth_ppm=float(1e6 * (radius_re(m) / RSTAR_RE) ** 2),
                        b_times=[float(v) for v in pred[k0 + 56:k0 + 110]], b_all=[float(v) for v in pred[k0:k0 + 110]], family_P=Pc, ttv_amp_min=float(1440 * (ttv.max() - ttv.min()) / 2)))
json.dump(dict(which=which, M_star=MS, solutions=out), open(f'searches/TTS-0155/data/pred_{which}_{MS}.json', 'w'))
print(len(out), 'solutions; chi2 recheck max', max(o['chi2'] for o in out))
