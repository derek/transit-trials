"""If the companion orbits in the same plane as planet b it crosses the star too. For each fitting solution, stack the
TESS light at the companion's own predicted crossing times (from the same simulation, so its own timing shifts are
included) and compare the measured dip with the dip its mass implies."""
import json, sys, numpy as np, ttvfast
from ttvfast import models
sys.argv = [sys.argv[0], 'searches/TTS-0138/timing/data/times.json'] + sys.argv[1:]
import ttvgrid as g
which, MS = sys.argv[2], float(sys.argv[3])
G = json.load(open(f'searches/TTS-0157/data/grid_{which}_{MS}.json'))
import transit.data as _d
_L = _d.load(138588540); t = np.asarray(_L['t']); f = np.asarray(_L['f'], float); ok = np.isfinite(f); t, f = t[ok], f[ok] / np.nanmedian(f[ok])
P_B, DUR_B = 29.8714, 3.7 / 24
tb_seen = np.array(g.load(which)[1]) if True else None
# blank planet b's own dips (as seen) and the Sector 75 dip at NASA's time + 152 min
allb = np.array(json.load(open(sys.argv[1]))['all_six']['times'][5]['tc'][1:2] + list(g.load('all_six')[1]))
keep = np.ones(len(t), bool)
for x in allb: keep &= np.abs(t - x) > 0.4
t, f = t[keep], f[keep]
RSTAR_RE = 0.7355 * 109.1
def radius_re(m): return np.where(m < 2.04, m ** 0.279, np.where(m < 132, 0.808 * m ** 0.589, 12.0))
def stack(times, dur, plant=0.0):
    ins, outs, n = [], [], 0
    ff = f.copy()
    if plant:
        for x in times: ff[np.abs(t - x) < dur / 2] -= plant
    for x in times:
        w = np.abs(t - x)
        i = w < dur / 2; o = (w > dur) & (w < 2.5 * dur)
        if i.sum() >= 5 and o.sum() >= 10:
            n += 1; base = np.median(ff[o]); ins.append(ff[i] - base); outs.append(ff[o] - base)
    if n == 0: return n, np.nan, np.nan
    ii = np.concatenate(ins); oo = np.concatenate(outs)
    dep = -ii.mean(); sd = np.std(oo) / np.sqrt(len(ii)) * 2.0   # x2 for red noise (rough, stated)
    return n, dep, sd
rng = np.random.default_rng(2); res = []
for b in G['bins']:
    good = [x for x in b['good'] if x[7] < 9.49]
    for x in [good[i] for i in rng.permutation(len(good))[:40]]:
        lm, Pc, ec, wc, Mc, eb, wb, c2 = x; m = 10 ** lm
        K = 28.43 * (m * g.ME / g.MJ) * (Pc / 365.25) ** (-1 / 3) * MS ** (-2 / 3) / np.sqrt(1 - ec ** 2)
        if K >= 78: continue
        pl = [models.Planet(g.MB, g.PB, eb, 90., 0., wb, 0.), models.Planet(m * g.ME, Pc, ec, 90., 0., wc, Mc)]
        r = ttvfast.ttvfast(pl, MS, 1690.0, g.PB / 40, 3400.0)['positions']
        idx = np.asarray(r[0]); tt = np.asarray(r[2]); tcc = np.sort(tt[(idx == 1) & (tt > 0)])
        # the simulation's clock is tied to b's simulated dips; shift it onto the measured ones (same epoch match as the fit)
        tbs = np.sort(tt[(idx == 0) & (tt > 0)]); ep, tc, er = g.load(which)
        best = None
        for k0 in range(0, len(tbs) - ep.max()):
            sh = np.average(tc - tbs[k0 + ep], weights=1 / er ** 2); c_ = np.sum(((tc - tbs[k0 + ep] - sh) / er) ** 2)
            if best is None or c_ < best[0]: best = (c_, sh)
        tcc = tcc + best[1]
        dur = DUR_B * (Pc / P_B) ** (1 / 3)
        n, dep, sd = stack(tcc, dur)
        exp = float(1e6 * (radius_re(m) / RSTAR_RE) ** 2)
        _, dep_pl, _ = stack(tcc, dur, plant=exp * 1e-6)
        res.append(dict(Pc=Pc, m_earth=m, K=K, n_crossings_with_data=n, measured_ppm=None if n == 0 else 1e6 * dep, err_ppm=None if n == 0 else 1e6 * sd,
                        expected_ppm=exp, planted_recovered_ppm=None if n == 0 else 1e6 * dep_pl, excluded_if_same_plane=bool(n > 0 and (exp - 1e6 * dep) > 3 * 1e6 * sd)))
json.dump(dict(which=which, note=__doc__, solutions=res), open(f'searches/TTS-0157/data/cdips_{which}_{MS}.json', 'w'), indent=1)
R = res; ex = sum(r['excluded_if_same_plane'] for r in R); nd = sum(r['n_crossings_with_data'] == 0 for r in R)
rec=[r['planted_recovered_ppm']-r['measured_ppm'] for r in R if r['n_crossings_with_data']]; ex_=[r['expected_ppm'] for r in R if r['n_crossings_with_data']]
print('planted check: recovered/expected median %.2f min %.2f' % (np.median(np.array(rec)/np.array(ex_)), np.min(np.array(rec)/np.array(ex_))))
print(len(R), 'solutions; excluded if same plane:', ex, '; no crossing in data:', nd)
for r in R:
    if not r['excluded_if_same_plane']: print({k: (round(v, 1) if isinstance(v, float) else v) for k, v in r.items()})
