"""Sector 81 (2024) has no TESS-SPOC light curve for this star, only QLP. Fit s03's eclipse template (data/template.json)
to each sector-81 eclipse in the QLP curve (through hunt_kit's QLP bundle, shared cache via lccache) and compare the
times with the straight-line ephemeris from sectors 14-55 (data/timing.json). A different pipeline, so this is a check,
not part of s03's fit."""
import sys, json
sys.path.insert(0, '../../tools')
import numpy as np, hunt_kit as hk
from transit import data
tp = json.load(open('data/template.json')); tm = json.load(open('data/timing.json'))
P, T0, half = tm['P'], tm['T0_btjd'], tp['half_width_d']
d = data.lc.lightcurve(244352837, 'qlp'); lc = data.from_bundle(hk._qlp_bundle(d))
t, f, e, q, s = (np.asarray(lc[k], float) for k in 'tfeqs')
ok = (q == 0) & np.isfinite(f) & np.isfinite(e) & (s == 81); t, f, e = t[ok], f[ok], e[ok]
f /= np.median(f); e = np.where(e > 0, e, np.nanstd(np.diff(f)) / np.sqrt(2))
tmpl = lambda dt: np.interp(dt / tp['P_fold'], tp['phase'], tp['flux'], left=1, right=1)
shifts = np.linspace(-0.03, 0.03, 1201); rows = []
for n in range(int(np.floor((t.min() - T0) / P)), int(np.ceil((t.max() - T0) / P)) + 1):
    tc = T0 + n * P; m = np.abs(t - tc) < 2 * half + 0.03
    inm = np.abs(t - tc) < half
    if inm.sum() < 4 or (t[inm] < tc).sum() < 1 or (t[inm] > tc).sum() < 1: continue
    chi = []
    for dd in shifts:
        mod = 1 - tmpl(t[m] - tc - dd); A = np.vstack([np.ones(m.sum()), mod]).T / e[m][:, None]
        c, *_ = np.linalg.lstsq(A, f[m] / e[m], rcond=None); chi.append((((f[m] - c[0] - c[1] * mod) / e[m]) ** 2).sum())
    chi = np.array(chi); i = int(np.argmin(chi))
    if i in (0, len(chi) - 1): continue
    red = max(chi[i] / max(m.sum() - 3, 1), 1); ins = shifts[chi <= chi[i] + red]
    rows.append(dict(n=n, oc_min=float(shifts[i] * 1440), err_min=float(max(np.ptp(ins) / 2, shifts[1] - shifts[0]) * 1440), npts=int(m.sum())))
oc = np.array([r['oc_min'] for r in rows]); er = np.array([r['err_min'] for r in rows])
mean = float(np.average(oc, weights=1 / er ** 2)) if len(rows) else None
merr = float(np.sqrt(1 / (1 / er ** 2).sum())) if len(rows) else None
ext = (tm['P_err'] * np.mean([r['n'] for r in rows]) * 1440) if rows else None
out = dict(source='QLP (lccache)', sector=81, cadence_min=float(np.median(np.diff(t)) * 1440), n_eclipses=len(rows), events=rows,
           mean_oc_min=mean, mean_oc_err_min=merr, ephemeris_extrapolation_err_min=float(ext) if ext else None,
           years_after_sector14=float((t.mean() - 1696.8) / 365.25))
json.dump(out, open('data/sector81_qlp.json', 'w'), indent=1); print(json.dumps({k: v for k, v in out.items() if k != 'events'}, indent=1))
