"""Eclipses per sector, after removing the neighbour's 1.6946-d light (harmonics 3-6 fitted out of eclipse, s02):
primary and secondary depth (mean within +-0.004 phase of each minimum, minus the out-of-eclipse median), and the
time of primary minimum per sector (centre of a parabola fit to the 0.012-phase core) against one straight
ephemeris: does the period hold steady? Errors: scatter out of eclipse / sqrt(n). Measures only."""
import json, numpy as np
t, f, s = np.load('data/lc.npy'); A = json.load(open('data/lc_analysis.json')); W = json.load(open('data/wave.json'))
P, T0, phs = A['P_ecl'], A['T0'], A['secondary_phase']; P4 = 4 * W['P_w']
def D(tt): w = 2 * np.pi * tt / P4; return np.column_stack([np.ones_like(tt)] + [g(k * w) for k in range(3, 7) for g in (np.cos, np.sin)])
out = {}
for q in [int(x) for x in np.unique(s)]:
    m = s == q; tt, ff = t[m], f[m]
    pp = ((tt - T0) / P + 0.25) % 1 - 0.25; ecl = (np.abs(pp) < 0.02) | (np.abs(pp - phs) < 0.02)
    c, *_ = np.linalg.lstsq(D(tt[~ecl]), ff[~ecl], rcond=None); r = ff - D(tt) @ c
    oot = ~ecl; sd = 1.4826 * np.median(np.abs(r[oot] - np.median(r[oot])))
    o = dict(n=int(m.sum()), cadence_min=float(np.median(np.diff(tt)) * 1440), oot_scatter_ppm=float(sd * 1e6))
    for lab, c0 in (('primary', 0.0), ('secondary', phs)):
        core = np.abs(pp - c0) < 0.004; n = int(core.sum())
        o[lab] = dict(n=n, depth_ppm=float(-(np.mean(r[core]) - np.median(r[oot])) * 1e6) if n else None,
                      err_ppm=float(sd / np.sqrt(n) * 1e6) if n else None, n_events=int(len(np.unique(np.round((tt[core] - T0 - c0 * P) / P)))))
    # time of minimum: parabola on phase-folded core of primary
    core = np.abs(pp) < 0.012
    if core.sum() > 10:
        k = np.polyfit(pp[core] * P, r[core], 2); o['primary_min_offset_min'] = float(-k[1] / (2 * k[0]) * 1440)
    out[str(q)] = o; print(q, json.dumps(o))
json.dump(out, open('data/eclipses_by_sector.json', 'w'), indent=1)
