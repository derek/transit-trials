#!/usr/bin/env python3
"""TTS-0306 step 2: cutoffs, then grade. python s02_grade.py <raw_dir> <out_data_dir>
V1 (the plan): per-star cutoffs from arm C_set only.   V2 (deviation, added after V1's check-half false alarms came out ~4%, not ~1%):
per-star cutoffs from C_set + C_check pooled (twice the draws, both halves of the period). Both are reported; V1 is the plan's, V2 is the safer."""
import glob, json, os, sys
import numpy as np, pandas as pd
STATS = ('timing', 'duration', 'extra_stack', 'extra_single')
alpha = 1 - (1 - .01) ** (1 / len(STATS))


def wilson(k, n, z=1.96):
    if n == 0: return (np.nan, np.nan)
    p = k / n; d = 1 + z * z / n; c = (p + z * z / (2 * n)) / d
    h = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return max(0, c - h), min(1, c + h)


def crossing(x, rec, level):
    if rec[0] >= level: return '<%g' % x[0]
    for j in range(1, len(x)):
        if rec[j] >= level:
            return '%.2f' % (x[j-1] + (level - rec[j-1]) / (rec[j] - rec[j-1]) * (x[j] - x[j-1]))
    return '>%g' % x[-1]


raw, out = sys.argv[1], sys.argv[2]
os.makedirs(out, exist_ok=True)
stars, notread = [], []
for fn in sorted(glob.glob(raw + '/*.json')):
    r = json.load(open(fn)); (notread if 'error' in r else stars).append(r)
json.dump([dict(kepoi=r['kepoi'], error=r['error']) for r in notread], open(out + '/not_read.json', 'w'), indent=1)
cls = lambda c: 'quiet' if c <= 60 else 'typical'
for V in ('V1', 'V2'):
    S_rows, G_rows = [], []
    for r in stars:
        df = pd.DataFrame(r['cases'])
        pool = df[df.arm == 'C_set'] if V == 'V1' else df[df.arm.isin(['C_set', 'C_check'])]
        cut = {}
        for s in STATS:
            v = pool[s].dropna()
            cut[s] = float(np.quantile(v, 1 - alpha)) if len(v) >= 50 else np.inf
        df['measured'] = df[list(STATS)].notna().all(axis=1)
        df['fired'] = pd.DataFrame({s: df[s].notna() & (df[s] > cut[s]) for s in STATS}).any(axis=1) & df.measured
        a = df[df.arm == 'A'].iloc[0]
        chk, rsu = df[df.arm == 'C_check'], df[df.arm == 'C_rsu']
        sr = dict(kepoi=r['kepoi'], kepid=r['kepid'], cdpp6=r['cdpp6'], P=r['P'], rp_re=round(r['rp_re'], 2), mass_me=round(r['mass_me'], 1), n_transits=r['n_transits_in_span'],
                  A_measured=bool(a.measured), A_fired=bool(a.fired), A_which=','.join(s for s in STATS if a[s] == a[s] and a[s] is not None and a[s] > cut[s]),
                  check_n=int(chk.measured.sum()), check_fa=int(chk.fired.sum()), rsu_n=int(rsu.measured.sum()), rsu_fa=int(rsu.fired.sum()), key_sha=r['answer_key_sha256'][:12])
        S_rows.append(sr)
        for _, c in df[df.arm.isin(['B', 'D'])].iterrows():
            G_rows.append(dict(kepoi=r['kepoi'], cdpp6=r['cdpp6'], arm=c.arm, moon_re=c.moon_re, sep=c.sep_bin, q=c.q, measured=bool(c.measured), fired=bool(c.fired),
                               A_fired=sr['A_fired'], A_measured=sr['A_measured']))
    S, G = pd.DataFrame(S_rows), pd.DataFrame(G_rows)
    S['cls'] = S.cdpp6.map(cls); G['cls'] = G.cdpp6.map(cls)
    S.to_csv('%s/per_star_%s.csv' % (out, V), index=False)
    L = ['== %s ==' % V]
    clean = set(S[S.A_measured & ~S.A_fired].kepoi); conf = S[S.A_measured & S.A_fired]; unm = S[~S.A_measured]
    L.append('stars read %d, not read %d; A measured+clean %d, A fired (confounded) %d, A not measured (<4 usable transits) %d' % (len(S), len(notread), len(clean), len(conf), len(unm)))
    L.append('A fired: ' + ', '.join('%s(%s)' % (k, w) for k, w in zip(conf.kepoi, conf.A_which)))
    for nm, fa, n in (('upside-down check half', S.check_fa.sum(), S.check_n.sum()), ('right-side-up null', S.rsu_fa.sum(), S.rsu_n.sum())):
        lo, hi = wilson(fa, n); L.append('%s false alarms: %d of %d = %.2f%% (95%% range %.1f-%.1f%%)' % (nm, fa, n, 100 * fa / n, 100 * lo, 100 * hi))
    tab = []
    for arm, pname, sel in (('B', 'real stars, A clean', lambda g: g[g.kepoi.isin(clean)]), ('B', 'real stars, all measured', lambda g: g), ('D', 'upside-down real noise, fake planet', lambda g: g)):
        for cl in ('quiet', 'typical', 'all'):
            for sep in (.1, .25, .4):
                g = sel(G[(G.arm == arm) & (G.sep == sep)])
                if cl != 'all': g = g[g.cls == cl]
                rad, rec = [], []
                for rd in sorted(g.moon_re.unique()):
                    x = g[g.moon_re == rd]; n = len(x); k = int(x.fired.sum()); lo, hi = wilson(k, n)
                    tab.append(dict(arm=arm, pool=pname, noise=cl, sep_hill=sep, moon_re=rd, n=n, not_measured=n - int(x.measured.sum()), fired=k, frac=round(k / n, 3), lo=round(lo, 3), hi=round(hi, 3), n_stars=x.kepoi.nunique()))
                    rad.append(rd); rec.append(k / n)
                if rad:
                    for t in tab[-len(rad):]: t['r50'] = crossing(rad, rec, .5); t['r90'] = crossing(rad, rec, .9)
    T = pd.DataFrame(tab); T.to_csv('%s/recovery_%s.csv' % (out, V), index=False)
    thr = T.drop_duplicates(['arm', 'pool', 'noise', 'sep_hill'])[['arm', 'pool', 'noise', 'sep_hill', 'r50', 'r90', 'n_stars']]
    thr.to_csv('%s/thresholds_%s.csv' % (out, V), index=False); L.append(thr.to_string(index=False))
    # by moon-to-planet mass ratio (host independent), B on clean stars, sep pooled
    qb = pd.cut(G.q, [0, .003, .01, .03, .1], labels=['<0.3%', '0.3-1%', '1-3%', '3-10%'])
    for arm, pname in (('B', 'real, A clean'), ('D', 'upside-down real noise')):
        g = G[(G.arm == arm) & (G.kepoi.isin(clean) if arm == 'B' else True)].copy(); g['qb'] = qb
        for b, x in g.groupby('qb', observed=True):
            n = len(x); k = int(x.fired.sum()); lo, hi = wilson(k, n)
            L.append('mass ratio %-7s %-26s fired %4d of %5d = %5.1f%% (%.0f-%.0f%%)' % (b, pname, k, n, 100 * k / n, 100 * lo, 100 * hi))
    # nulls fired for reference in same star: B fraction at tiny moons
    open('%s/SUMMARY_%s.txt' % (out, V), 'w').write('\n'.join(L) + '\n'); print('\n'.join(L))
    G.to_csv('%s/graded_cases_%s.csv' % (out, V), index=False)
