"""Apply scripts/rule.py to the fetched light curves; writes data/per_star.csv and data/results.json. No thresholds here."""
import os, sys, json
sys.path.insert(0, os.path.dirname(__file__))
import numpy as np, pandas as pd
import rule as R
D = '/home/user/transit-trials/searches/TTS-0170/data/'
S = pd.read_csv(D + 'stars.csv')
def wilson(k, n, z=1.96):
    if not n: return (np.nan, np.nan)
    p = k / n; c = (p + z * z / (2 * n)) / (1 + z * z / n); h = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return (max(0, c - h), min(1, c + h))
def band_stats(t, f, P, T14, depth_ppm):
    """t, f: epochs and positive flux. Returns dict n, sigma_ppm, n_in, snr."""
    ok = np.isfinite(t) & np.isfinite(f) & (f > 0); f = f[ok]
    if len(f) < 5: return dict(n=int(len(f)), sigma_ppm=np.nan, n_in=np.nan, snr=np.nan)
    rel = f / np.median(f); s = 1.4826 * np.median(np.abs(rel - np.median(rel)))
    k = np.abs(rel - np.median(rel)) <= R.CLIP_SIGMA * s; rel = rel[k]
    s = 1.4826 * np.median(np.abs(rel - np.median(rel))); n = len(rel)
    n_in = n * (T14 / 24.0) / P
    snr = depth_ppm * 1e-6 / (s / np.sqrt(n_in)) if n_in > 0 and s > 0 else np.nan
    return dict(n=int(n), sigma_ppm=s * 1e6, n_in=n_in, snr=snr)
def load(survey, tic):
    p = D + ('gaia/%d.csv' if survey == 'gaia' else 'ztf/%d.csv') % tic
    if not os.path.exists(p): return None
    d = pd.read_csv(p)
    if survey == 'ztf':
        d['flux'] = 10 ** (-0.4 * d.mag)
    return d
rows = []
for r in S.itertuples():
    o = dict(group=r.group, label=r.label, tic=r.tic, Tmag=r.Tmag, P=r.P, T14_h=r.T14_h, depth_ppm=r.depth_ppm)
    for sv, bd in R.BANDS.items():
        d = load(sv, r.tic)
        for b in [bd['blue'], bd['red']] + bd['also']:
            if d is None or not np.isfinite(r.T14_h) or not np.isfinite(r.depth_ppm): st = dict(n=0, sigma_ppm=np.nan, n_in=np.nan, snr=np.nan)
            else:
                g = d[d.band == b]; st = band_stats(g.time.values if sv == 'gaia' else g.mjd.values, g.flux.values, r.P, r.T14_h, r.depth_ppm)
            for k, v in st.items(): o['%s_%s_%s' % (sv, b, k)] = v
        def seen(b, thr): return o['%s_%s_n_in' % (sv, b)] >= R.MIN_IN_TRANSIT and o['%s_%s_snr' % (sv, b)] >= thr
        o[sv + '_seen_any'] = any(seen(b, R.SEEN_SNR) for b in [bd['blue'], bd['red']] + bd['also'])
        o[sv + '_colour_seen'] = bool(seen(bd['blue'], R.SEEN_SNR) and seen(bd['red'], R.SEEN_SNR))
        o[sv + '_colour_testable'] = bool(seen(bd['blue'], R.TESTABLE_SNR) and seen(bd['red'], R.TESTABLE_SNR))
        sb, sr = o['%s_%s_snr' % (sv, bd['blue'])], o['%s_%s_snr' % (sv, bd['red'])]
        o[sv + '_ratio_err'] = float(np.sqrt(1 / sb ** 2 + 1 / sr ** 2)) if sb > 0 and sr > 0 else np.nan   # 1-sigma error on the blue/red depth ratio
    o['any_testable'] = o['gaia_colour_testable'] or o['ztf_colour_testable']
    o['any_colour_seen'] = o['gaia_colour_seen'] or o['ztf_colour_seen']
    rows.append(o)
P = pd.DataFrame(rows); P.to_csv(D + 'per_star.csv', index=False)
gs = pd.read_csv(D + 'gaia_status.csv'); zs = pd.read_csv(D + 'ztf_status.csv')
res = {'n_stars': len(P), 'groups': {}}
P = P.merge(gs[['tic', 'status']].rename(columns={'status': 'gaia_status'}), on='tic', how='left').merge(zs[['tic', 'status']].rename(columns={'status': 'ztf_status'}), on='tic', how='left')
def summarise(X):
    n = len(X); out = {'n': n}
    out['gaia_status'] = X.gaia_status.str.split(':').str[0].value_counts().to_dict(); out['ztf_status'] = X.ztf_status.str.split(' ').str[0].value_counts().to_dict()
    for k in ['gaia_seen_any', 'ztf_seen_any', 'gaia_colour_seen', 'ztf_colour_seen', 'gaia_colour_testable', 'ztf_colour_testable', 'any_colour_seen', 'any_testable']:
        c = int(X[k].sum()); lo, hi = wilson(c, n); out[k] = dict(count=c, lo=round(lo, 3), hi=round(hi, 3))
    t = X[X.any_testable]; out['median_ratio_err_testable'] = float(np.nanmedian(np.where(t.gaia_colour_testable, t.gaia_ratio_err, t.ztf_ratio_err))) if len(t) else None
    return out
res['all'] = summarise(P)
for g, X in P.groupby('group'): res['groups'][g] = summarise(X)
res['testable_stars'] = P[P.any_testable][['group', 'label', 'tic', 'Tmag', 'depth_ppm', 'gaia_colour_testable', 'ztf_colour_testable']].to_dict('records')
res['colour_seen_not_testable'] = P[P.any_colour_seen & ~P.any_testable][['group', 'label', 'tic', 'Tmag', 'depth_ppm']].to_dict('records')
json.dump(res, open(D + 'results.json', 'w'), indent=1, default=float)
print(json.dumps({k: v for k, v in res.items() if k not in ('testable_stars', 'colour_seen_not_testable')}, indent=1, default=float)[:6000]); print(len(res['testable_stars']), 'testable')
