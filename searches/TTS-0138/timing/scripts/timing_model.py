"""Step 4 of the timing follow-up: which orbits do the six dip times allow?

Reads data/times.json (fit_times.py). Fits (a) a straight-line schedule (no timing shifts) and
(b) a straight line plus one sine wave, the usual shape of timing shifts caused by a second planet
near an orbital resonance, over a grid of sine periods ("super-periods"). For each super-period that
fits, lists the second-planet periods near the common resonances that would give it.
Writes data/timing_model.json.
"""
import json, numpy as np
from scipy import stats

D = json.load(open('data/times.json'))
out = {'note': __doc__.strip(), 'runs': {}}
for run in ('all_six', 'without_s75'):
    T = D[run]['times']
    n = np.array([t['epoch'] for t in T], float)
    tc = np.array([t['tc'][1] for t in T])
    err = np.array([t['err_min'] for t in T]) / 1440.0
    w = 1 / err
    # (a) straight line
    A = np.vstack([np.ones_like(n), n]).T
    c, *_ = np.linalg.lstsq(A * w[:, None], tc * w, rcond=None)
    res = tc - A @ c
    chi2 = float(np.sum((res / err) ** 2)); dof = len(n) - 2
    lin = dict(T0=c[0], P=c[1], chi2=chi2, dof=dof, p_value=float(stats.chi2.sf(chi2, dof)),
               residuals_min=(res * 1440).round(1).tolist(),
               err_min=(err * 1440).round(1).tolist(),
               sigma_equiv=float(stats.norm.isf(stats.chi2.sf(chi2, dof) / 2)) if stats.chi2.sf(chi2, dof) > 0 else None)
    # (b) line + sine over super-period grid
    P = c[1]
    grid = np.geomspace(2 * P, 4000, 4000)  # super-period in days
    rows = []
    for S in grid:
        ph = 2 * np.pi * n * P / S
        B = np.vstack([np.ones_like(n), n, np.sin(ph), np.cos(ph)]).T
        cc, *_ = np.linalg.lstsq(B * w[:, None], tc * w, rcond=None)
        r = tc - B @ cc
        rows.append((S, float(np.sum((r / err) ** 2)), float(np.hypot(cc[2], cc[3]) * 1440)))
    rows = np.array(rows)
    # super-periods that fit at the 95% level (chi2 for dof = 6-4 = 2)
    ok = rows[:, 1] < stats.chi2.isf(0.05, len(n) - 4)
    # contiguous fitting windows
    wins = []
    i = 0
    while i < len(rows):
        if ok[i]:
            j = i
            while j + 1 < len(rows) and ok[j + 1]:
                j += 1
            k = i + int(np.argmin(rows[i:j + 1, 1]))
            wins.append(dict(super_period_d=[round(rows[i, 0], 1), round(rows[j, 0], 1)],
                             best=round(rows[k, 0], 1), chi2_best=round(rows[k, 1], 2),
                             amplitude_min=round(rows[k, 2], 1)))
            i = j + 1
        else:
            i += 1
    # companion periods near j:j-1 (outer) or inner resonances that give each best super-period
    def companions(S):
        outl = []
        for (jj, kk) in [(2, 1), (3, 2), (4, 3), (5, 4), (3, 1), (5, 3)]:
            # outer companion P2 ~ (jj/kk) P ; super-period S = 1/|kk/P - jj/P2| ... generic j:k
            for sgn in (+1, -1):
                inv = (kk / P - sgn / S) / jj  # 1/P2 for outer:  jj/P2 - kk/P = -sgn/S
                if inv > 0:
                    P2 = 1 / inv
                    if abs(P2 / P - jj / kk) < 0.1 * jj / kk:
                        outl.append(dict(resonance='%d:%d outer' % (jj, kk), P2=round(P2, 2)))
                inv = (jj / P - sgn / S) / kk  # inner: jj/P - kk/P2 = sgn/S  -> P2 = kk/(jj/P - sgn/S)
                if inv > 0:
                    P2 = 1 / inv
                    if abs(P / P2 - jj / kk) < 0.1 * jj / kk:
                        outl.append(dict(resonance='%d:%d inner' % (jj, kk), P2=round(P2, 2)))
        return outl
    for wi in wins:
        wi['companion_periods_near_resonance'] = companions(wi['best'])
    out['runs'][run] = dict(linear=lin, sine_windows=wins, n_grid=len(grid),
                            fraction_of_grid_that_fits=float(ok.mean()),
                            chi2_cut_95=float(stats.chi2.isf(0.05, len(n) - 4)))
    print(run, 'linear chi2 %.1f dof %d p %.2e' % (chi2, dof, lin['p_value']), lin['residuals_min'])
    print('  fraction of super-periods that fit %.2f, windows %d' % (ok.mean(), len(wins)))
    for wi in wins[:12]:
        print('   ', wi['super_period_d'], wi['best'], wi['chi2_best'], wi['amplitude_min'],
              [(c['resonance'], c['P2']) for c in wi['companion_periods_near_resonance']])
json.dump(out, open('data/timing_model.json', 'w'), indent=1, default=float)
