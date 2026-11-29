"""Step 2 and 3: period check, then the time of every eclipse.

Period check (the Carousel lesson: catalogue periods can be twice or half the real one). At the catalogue
period: are odd and even main eclipses equally deep, and is there a different eclipse in between (where, how
deep)? Twice the period would show as odd != even; half the period as no second eclipse at all.

Timing: every main and second eclipse with a full window of data is fitted with the star's own eclipse shape
(the median of all eclipses, folded on their own times), letting the time, the depth and a straight-line
baseline float. Two passes: the second folds on the first pass's times, so the shape is not smeared by the
timing swing. Errors from the fit, scaled up by the scatter of each window's residuals (never down).
Usage: times.py waltz|beacon"""
from common import *
from scipy.optimize import least_squares
from scipy.ndimage import median_filter

s = star(sys.argv[1])
A = np.load(os.path.join(WORK, f"{s['key']}_lc.npy")); t, f, e, sec, cad = A.T
P = s['P']


def fold(tt, ff, T0, P, nb=400):
    ph = ((tt - T0) / P + 0.25) % 1 - 0.25
    b = np.linspace(-0.25, 0.75, nb + 1); i = np.digitize(ph, b) - 1
    med = np.array([np.nanmedian(ff[i == k]) if (i == k).sum() > 5 else np.nan for k in range(nb)])
    return 0.5 * (b[1:] + b[:-1]), med


# ---- reference epoch: deepest point of the fold
ph0, m0 = fold(t, f, t[0], P)
T0 = t[0] + ph0[np.nanargmin(m0)] * P
T0 += np.round((np.median(t) - T0) / P) * P                 # epoch near the middle of the data
ph, m = fold(t, f, T0, P)
ph = ph - ph[np.nanargmin(m)]; T0 += ph0[0] * 0             # (kept simple: refined by the timing below)
base = np.nanmedian(m[(np.abs(ph) > 0.1) & (np.abs(ph - 0.5) > 0.1)])
d0 = base - np.nanmin(m)
# second eclipse: deepest point away from phase 0
away = np.abs(((ph + 0.5) % 1) - 0.5) > 0.06
k2 = np.nanargmin(np.where(away, m, np.inf)); ph2 = ph[k2] % 1; d2 = base - m[k2]
# eclipse half-width: where the fold comes back within 15% of the depth of the baseline
def halfwidth(c, d):
    k = np.abs(((ph - c + 0.5) % 1) - 0.5) < 0.15
    x = np.abs(((ph[k] - c + 0.5) % 1) - 0.5); y = base - m[k]
    o = np.argsort(x); x, y = x[o], y[o]
    out = x[np.argmax(y < 0.15 * d)] if (y < 0.15 * d).any() else 0.05
    return float(out)
w1, w2 = halfwidth(0.0, d0), halfwidth(ph2, d2)
w2 = min(w2, 1.5 * w1)          # a shallow second eclipse on top of the stars' slow light changes: keep its window near the main one's

# odd / even main eclipses and the half-period test
n = np.round((t - T0) / P); inmain = np.abs((t - T0) / P - n) < 0.4 * w1
odd = inmain & (n % 2 == 1); even = inmain & (n % 2 == 0)
oe = dict(depth_odd=float(base - np.median(f[odd])), depth_even=float(base - np.median(f[even])),
          err=float(np.std(f[inmain]) / np.sqrt(min(odd.sum(), even.sum()))))
oe['sigma'] = abs(oe['depth_odd'] - oe['depth_even']) / oe['err'] / np.sqrt(2)
pc = dict(P_catalogue=P, T0=T0, main_depth=d0, second_phase=ph2, second_depth=d2, main_halfwidth_phase=w1,
          second_halfwidth_phase=w2, odd_even=oe,
          verdict=('period confirmed: odd and even main eclipses agree, and a different, shallower eclipse sits '
                   'between them' if oe['sigma'] < 3 and d2 < 0.8 * d0 and d2 > 5 * oe['err'] else 'CHECK BY HAND'))
dump(pc, os.path.join(s['data'], 'period_check.json'))
print(json.dumps(pc, indent=0, default=float))


def time_eclipses(T0, P, c, w, shift_of=None, passes=2):
    """c: phase of the eclipse, w: half-width in phase. shift_of(n) = expected offset (days) of cycle n."""
    win = 2.2 * w * P
    ncyc = np.arange(np.floor((t[0] - T0) / P) - 1, np.ceil((t[-1] - T0) / P) + 2)
    rows = []
    shift = (lambda nn: 0.0) if shift_of is None else shift_of
    for p_ in range(passes):
        # template from all windows folded on the current times
        X, Y = [], []
        for nn in ncyc:
            tc = T0 + (nn + c) * P + shift(nn)
            k = (np.abs(t - tc) < win) & (cad < 5)          # shape from 2-minute data only
            if k.sum() < 20: continue
            out = k & (np.abs(t - tc) > 1.15 * w * P)
            if out.sum() < 6: continue
            cf = np.polyfit(t[out] - tc, f[out], 1)
            X.append(t[k] - tc); Y.append(f[k] / np.polyval(cf, t[k] - tc))
        X = np.concatenate(X); Y = np.concatenate(Y); o = np.argsort(X); X, Y = X[o], Y[o]
        grid = np.linspace(-win, win, 241); dx = grid[1] - grid[0]
        tpl = np.array([np.median(Y[np.abs(X - g) < 1.5 * dx]) if (np.abs(X - g) < 1.5 * dx).sum() > 3 else 1.0 for g in grid])
        tpl = median_filter(tpl, 3, mode='nearest'); depth = 1 - tpl.min()
        def model(q, tt, cadmin=2.0):
            dt, sc, a0, a1 = q
            if cadmin > 5:      # long exposures (30-minute full frames) smear the shape: average over each exposure
                sub = np.linspace(-0.5, 0.5, 11) * cadmin / 1440
                prof = np.mean([np.interp(tt[:, None] - dt + sub[None, :], grid, tpl, left=1, right=1)], axis=0).mean(axis=1)
            else:
                prof = np.interp(tt - dt, grid, tpl, left=1, right=1)
            return (a0 + a1 * tt) * (1 - sc * (1 - prof))
        rows = []
        for nn in ncyc:
            tc = T0 + (nn + c) * P + shift(nn)
            k = np.abs(t - tc) < win
            ink = k & (np.abs(t - tc) < 0.8 * w * P)
            if k.sum() < (20 if np.median(cad[k]) < 5 else 8) or ink.sum() < (5 if np.median(cad[k]) < 5 else 3): continue
            # need data on both sides of mid-eclipse and some baseline on each side
            tt = t[k] - tc
            if (tt < -0.3 * w * P).sum() < 3 or (tt > 0.3 * w * P).sum() < 3: continue
            if (tt < -1.15 * w * P).sum() < 2 or (tt > 1.15 * w * P).sum() < 2: continue
            cm = float(np.median(cad[k]))
            r = least_squares(lambda q: (f[k] - model(q, tt, cm)) / e[k], [0, 1, 1, 0], x_scale=[1e-3, 0.1, 1e-3, 1e-3])
            res = (f[k] - model(r.x, tt, cm)) / e[k]; chi2r = np.sum(res ** 2) / max(k.sum() - 4, 1)
            try:
                cov = np.linalg.inv(r.jac.T @ r.jac) * max(chi2r, 1.0)
            except np.linalg.LinAlgError:
                continue
            dt, de = r.x[0], np.sqrt(cov[0, 0])
            if not (np.isfinite(de) and abs(dt) < 0.5 * w * P and 0.3 < r.x[1] < 3): continue
            rows.append((nn, tc + dt, de, r.x[1] * depth, chi2r, int(sec[k][0]), float(cad[k][0])))
        R = np.array(rows)
        # next pass: shift = smooth version of this pass's offsets (running median over ~30 days)
        off = R[:, 1] - (T0 + (R[:, 0] + c) * P)
        nn_, oo = R[:, 0], off
        def shift(nn, nn_=nn_, oo=oo):
            j = np.abs(nn_ - nn) < max(30 / P, 5)
            return float(np.median(oo[j])) if j.sum() else float(np.interp(nn, nn_, oo))
    return R, grid, tpl


import pandas as pd
out = []
for kind, c, w in (('main', 0.0, w1), ('second', ph2, w2)):
    R, grid, tpl = time_eclipses(T0, P, c, w)
    D = pd.DataFrame(R, columns=['cycle', 'T', 'err', 'depth', 'chi2r', 'sector', 'cadence_min']); D['kind'] = kind
    # 5-sigma clip against a 15-point running median of the offsets (flares, gaps, bad windows)
    off = (D['T'] - (T0 + (D['cycle'] + c) * P)) * 1440
    rm = pd.Series(off.values).rolling(15, center=True, min_periods=3).median().values
    bad = np.abs(off - rm) > 5 * np.maximum(D['err'] * 1440, np.median(D['err']) * 1440)
    # a fit that never moved off its start (flat shape under it) reports a near-zero error: drop it
    bad |= D['err'] < 0.25 * np.median(D['err'])
    D = D[~bad]; out.append(D)
    np.savetxt(os.path.join(s['data'], f'template_{kind}.csv'), np.c_[grid, tpl], delimiter=',', header='dt_days,flux', comments='')
    print(kind, len(D), 'eclipses', int(bad.sum()), 'clipped; median error %.3f min' % (np.median(D['err']) * 1440))
D = pd.concat(out).sort_values('T')
D.to_csv(os.path.join(s['data'], 'eclipse_times.csv'), index=False, float_format='%.9f')
