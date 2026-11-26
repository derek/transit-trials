"""Star-level stage: two more gates, then single-event and multi-event detection statistics.

E8 depth     event depth < 5% (a Jupiter in front of a Sun gives ~1%; deeper is a star)
E9 periodic  the event is NOT one of >= 4 similar dips that repeat on a strict period
             (within 72 min). Strictly periodic dips are eclipses (a wrong catalogue period or a
             second eclipsing pair in the aperture), not circumbinary transits, whose times wander.
Single-event cutoff (frozen before looking at real survivors, see threshold.json):
             per star max(Gumbel 0.1%-per-survey level of the null, that star's own null maximum)
Multi-event statistic S_k (k = 2..5): quadrature sum of the k strongest events that passed E1-E9,
             have depths within a factor 2 of each other, durations within a factor 3, and lie
             > 5 d apart. Cutoff = maximum S_k over all stars of the null run.
"""
import sys, json, itertools, numpy as np, pandas as pd
import search as S

DEPTH_MAX = 0.05
PER_TOL = 0.05     # days
NPER = 4           # 3 matches happen by chance among ~10 events (killed TOI-1338 b in testing)


def periodic_flags(E, pmax_chance=1e-3):
    """mark events that belong to >= NPER similar-depth dips on one strict period, where the
    alignment is unlikely by chance: binomial probability of that many matches among the other
    events (match chance 2*tol/P each), times the number of (pair, period) trials, < pmax_chance."""
    from scipy.stats import binom
    flag = np.zeros(len(E), bool); per = [np.nan] * len(E)
    t = E.tc.values; d = E.depth.values
    n = len(E); trials = []
    for i, j in itertools.combinations(range(n), 2):
        if not (0.7 < d[i] / d[j] < 1.43): continue
        dt = abs(t[j] - t[i])
        for m in range(1, 400):
            P = dt / m
            if P < 0.5: break
            trials.append((i, P))
    ntr = max(len(trials), 1)
    for i, P in trials:
        ph = (t - t[i]) / P
        near = (np.abs(ph - np.round(ph)) * P < PER_TOL) & (d / d[i] > 0.7) & (d / d[i] < 1.43)
        k = int(near.sum())
        if k < NPER: continue
        p = min(2 * PER_TOL / P, 1.0)
        if binom.sf(k - 3, n - 2, p) * ntr < pmax_chance:
            flag |= near
            for q in np.where(near)[0]: per[q] = P
    return flag, per


PBIN = {}


def gate_stars(G):
    if not PBIN:
        import glob
        for f in glob.glob(f'{S.ROOT}/meta_real.csv'):
            m = pd.read_csv(f); PBIN.update(dict(zip(m.tic, m.P)))
    out = []
    for tic, E in G.groupby('tic'):
        E = E.copy()
        E['E8_depth'] = np.where(E.depth < DEPTH_MAX, 'pass', 'fail')
        cand = E[(E.pre_ses == 'pass') & (E.E8_depth == 'pass')]
        E['E9_periodic'] = 'pass'; E['E9_period'] = np.nan
        if len(cand) >= NPER:
            f, p = periodic_flags(cand)
            E.loc[cand.index[f], 'E9_periodic'] = 'fail'
            E.loc[cand.index, 'E9_period'] = p
        # E9b: a train of >= 4 similar dips spaced by whole binary periods, allowing a slow drift
        # (0.1 d + 2e-4 x separation): eclipse leftovers whose times wander (e.g. TIC 55652896)
        E['E9b_binary_train'] = 'pass'
        if len(cand) >= 4 and tic in PBIN:
            P = PBIN[tic]; t = cand.tc.values; d = cand.depth.values
            for a in range(len(cand)):
                dt = t - t[a]; tol = 0.1 + 2e-4 * np.abs(dt)
                off = np.abs(dt - np.round(dt / P) * P)
                m = (off < tol) & (d / d[a] > 0.7) & (d / d[a] < 1.43)
                if m.sum() >= 4: E.loc[cand.index[m], 'E9b_binary_train'] = 'fail'
        E['gated'] = (E.pre_ses == 'pass') & (E.E8_depth == 'pass') & (E.E9_periodic == 'pass') & (E.E9b_binary_train == 'pass')
        out.append(E)
    return pd.concat(out)


def multi_stat(E, k):
    g = E[E.gated].sort_values('ses', ascending=False).head(10)
    best = (0.0, None)
    for c in itertools.combinations(range(len(g)), k):
        x = g.iloc[list(c)]
        if x.depth.max() / x.depth.min() > 2 or x.h.max() / x.h.min() > 3: continue
        tt = np.sort(x.tc.values)
        if np.any(np.diff(tt) < 5): continue
        s = float(np.sqrt((x.ses ** 2).sum()))
        if s > best[0]: best = (s, tuple(np.round(x.tc.values, 3)))
    return best


def stars_table(G):
    rows = []
    for tic, E in G.groupby('tic'):
        r = dict(tic=tic, n_events=len(E), n_gated=int(E.gated.sum()),
                 s1=float(E[E.gated].ses.max()) if E.gated.any() else 0.0)
        for k in (2, 3, 4, 5):
            s, tcs = multi_stat(E, k); r[f's{k}'] = s; r[f's{k}_tc'] = tcs
        rows.append(r)
    return pd.DataFrame(rows)


if __name__ == '__main__':
    out = {}
    for mode in ('inverted', 'real', 'injected'):
        G = gate_stars(pd.read_csv(f'{S.ROOT}/gated_{mode}.csv'))
        G.to_csv(f'{S.ROOT}/gated2_{mode}.csv', index=False)
        ST = stars_table(G); ST.to_csv(f'{S.ROOT}/stars_{mode}.csv', index=False)
        out[mode] = ST
    N = out['inverted']
    T = json.load(open(f'{S.ROOT}/threshold.json'))
    # heavy-tailed stars (own null single event above the survey Gumbel level, e.g. flaring stars)
    # get their own null maxima as cutoffs; every other star gets the ensemble maximum of the rest
    heavy = N.s1 > T['gumbel_0p1pct_survey']
    T['heavy_null_stars'] = [int(x) for x in N[heavy].tic]
    T['multi_cut'] = {f's{k}': float(np.ceil(N[~heavy][f's{k}'].max() * 10) / 10) for k in (2, 3, 4, 5)}
    # never let s(k+1) sit below the s(k) cutoff
    for k in (3, 4, 5): T['multi_cut'][f's{k}'] = max(T['multi_cut'][f's{k}'], T['multi_cut'][f's{k-1}'])
    T['single_rule'] = 'per star: max(gumbel_0p1pct_survey, own null s1 after E1-E9)'
    T['multi_rule'] = 'per star: max(multi_cut[sk] from non-heavy null stars, own null sk)'
    T['own_null'] = {int(r.tic): dict(s1=r.s1, s2=r.s2, s3=r.s3, s4=r.s4, s5=r.s5) for r in N.itertuples() if r.s1 > 0}
    json.dump(T, open(f'{S.ROOT}/threshold.json', 'w'), indent=1)
    print('multi cuts', T['multi_cut'], 'heavy', T['heavy_null_stars'])
