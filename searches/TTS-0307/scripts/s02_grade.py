#!/usr/bin/env python3
"""TTS-0307 step 2: cutoffs from the upside-down nulls, four-fold out-of-sample false-alarm check, then grade fit and screens.
    python s02_grade.py <raw_dir> <out_data_dir>"""
import glob, json, os, sys
import numpy as np, pandas as pd
SCR = ('s_timing', 's_duration', 's_extra_stack', 's_extra_single')
A_SCR = 1 - (1 - .01) ** (1 / 4.)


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


def cut_fit(null):
    v = null.fit_dchi2.dropna()
    return float(np.quantile(v, .99)) if len(v) >= 40 else np.inf


def cut_scr(null):
    out = {}
    for s in SCR:
        v = null[s].dropna()
        out[s] = float(np.quantile(v, 1 - A_SCR)) if len(v) >= 40 else np.inf
    return out


def fired_fit(df, c): return df.fit_dchi2.notna() & (df.fit_dchi2 > c)
def meas_scr(df): return df[list(SCR)].notna().all(axis=1)
def fired_scr(df, c): return pd.DataFrame({s: df[s].notna() & (df[s] > c[s]) for s in SCR}).any(axis=1) & meas_scr(df)


raw, out = sys.argv[1], sys.argv[2]
os.makedirs(out, exist_ok=True)
S_rows, G = [], []
notread = []
for fn in sorted(glob.glob(raw + '/*.json')):
    r = json.load(open(fn))
    if 'error' in r:
        notread.append(dict(kepoi=r['kepoi'], error=r['error'])); continue
    df = pd.DataFrame(r['cases'])
    for c in SCR + ('fit_dchi2',):
        df[c] = pd.to_numeric(df[c], errors='coerce')
    null = df[df.arm.str.match(r'C\d')]
    # four-fold out-of-sample false alarms
    fa = dict(fit=[0, 0], scr=[0, 0])
    for b in range(4):
        tr, te = null[null.arm != 'C%d' % b], null[null.arm == 'C%d' % b]
        m = te.fit_dchi2.notna(); fa['fit'][0] += int(fired_fit(te, cut_fit(tr)).sum()); fa['fit'][1] += int(m.sum())
        m = meas_scr(te); fa['scr'][0] += int(fired_scr(te, cut_scr(tr)).sum()); fa['scr'][1] += int(m.sum())
    cf, cs = cut_fit(null), cut_scr(null)
    df['fit_meas'] = df.fit_dchi2.notna(); df['fit_fired'] = fired_fit(df, cf)
    df['scr_meas'] = meas_scr(df); df['scr_fired'] = fired_scr(df, cs)
    a = df[df.arm == 'A'].iloc[0]
    S_rows.append(dict(kepoi=r['kepoi'], kepid=r['kepid'], cdpp6=r['cdpp6'], P=r['P'], rp_re=round(r['rp_re'], 2), mass_me=round(r['mass_me'], 1), n_transits=r['n_transits_in_span'],
                       fit_n_used=a.fit_n, fit_cut=round(cf, 1), A_fit_dchi2=None if pd.isna(a.fit_dchi2) else round(float(a.fit_dchi2), 1), A_fit_meas=bool(a.fit_meas), A_fit_fired=bool(a.fit_fired),
                       A_fit_moon_re=a.fit_moon_re, A_fit_q=a.fit_q, A_scr_meas=bool(a.scr_meas), A_scr_fired=bool(a.scr_fired),
                       null_fit_n=fa['fit'][1], null_fit_fa=fa['fit'][0], null_scr_n=fa['scr'][1], null_scr_fa=fa['scr'][0], key_sha=r['answer_key_sha256'][:12]))
    m = df[df.arm.isin(['B', 'BH'])].copy(); m['kepoi'] = r['kepoi']; m['cdpp6'] = r['cdpp6']
    m['A_fit_ok'] = bool(a.fit_meas and not a.fit_fired); m['A_scr_ok'] = bool(a.scr_meas and not a.scr_fired)
    G.append(m[['kepoi', 'cdpp6', 'arm', 'moon_re', 'sep_bin', 'q', 'fit_meas', 'fit_fired', 'scr_meas', 'scr_fired', 'A_fit_ok', 'A_scr_ok', 'fit_dchi2']])
S = pd.DataFrame(S_rows); G = pd.concat(G) if G else pd.DataFrame()
S.to_csv(out + '/per_star.csv', index=False); G.to_csv(out + '/graded_cases.csv.gz', index=False)
json.dump(notread, open(out + '/not_read.json', 'w'), indent=1)
L = ['stars read %d, not read %d' % (len(S), len(notread))]
for nm, mc, fc in (('fit', 'A_fit_meas', 'A_fit_fired'), ('screens', 'A_scr_meas', 'A_scr_fired')):
    L.append('%s: arm A measured %d, fired (confounded) %d [%s], clean %d, not measured %d' % (nm, S[mc].sum(), S[fc].sum(), ', '.join(S[S[fc]].kepoi), (S[mc] & ~S[fc]).sum(), (~S[mc]).sum()))
for nm, k, n in (('fit', S.null_fit_fa.sum(), S.null_fit_n.sum()), ('screens', S.null_scr_fa.sum(), S.null_scr_n.sum())):
    lo, hi = wilson(k, n); L.append('%s out-of-sample (four-fold) false alarms on upside-down nulls: %d of %d = %.2f%% (95%% range %.1f-%.1f%%)' % (nm, k, n, 100 * k / n, 100 * lo, 100 * hi))
both = set(S[S.A_fit_meas & ~S.A_fit_fired & S.A_scr_meas & ~S.A_scr_fired].kepoi)
L.append('stars clean for BOTH methods (paired comparison): %d' % len(both))
tab = []
for arm in ('B', 'BH'):
    for pool, sel in (('paired: clean for both', lambda g: g[g.kepoi.isin(both)]), ('each method on its own clean stars', None)):
        for sep in (.1, .25, .4):
            for meth in ('fit', 'scr', 'either'):
                g = G[(G.arm == arm) & (G.sep_bin == sep)]
                if sel is not None: g = sel(g)
                elif meth == 'either': continue
                else: g = g[g['A_%s_ok' % meth]]
                rad, rec = [], []
                for rd in sorted(g.moon_re.unique()):
                    x = g[g.moon_re == rd]; n = len(x)
                    f = (x.fit_fired | x.scr_fired) if meth == 'either' else x[meth + '_fired']
                    k = int(f.sum()); lo, hi = wilson(k, n)
                    tab.append(dict(arm=arm, pool=pool, sep_hill=sep, method=meth, moon_re=rd, n=n, fired=k, frac=round(k / n, 3), lo=round(lo, 3), hi=round(hi, 3), n_stars=x.kepoi.nunique()))
                    rad.append(rd); rec.append(k / n)
                for t in tab[-len(rad):]: t['r50'] = crossing(rad, rec, .5); t['r90'] = crossing(rad, rec, .9)
T = pd.DataFrame(tab); T.to_csv(out + '/recovery.csv', index=False)
thr = T.drop_duplicates(['arm', 'pool', 'sep_hill', 'method'])[['arm', 'pool', 'sep_hill', 'method', 'r50', 'r90', 'n_stars']]
thr.to_csv(out + '/thresholds.csv', index=False); L.append(thr.to_string(index=False))
for arm in ('B', 'BH'):
    x = T[(T.arm == arm) & (T.pool == 'paired: clean for both') & (T.sep_hill == .25)]
    L.append('\n%s, paired, 0.25 Hill:' % arm)
    L.append(x.pivot(index='moon_re', columns='method', values='frac').join(x[x.method == 'fit'].set_index('moon_re')[['n', 'n_stars']]).to_string())
    g = G[(G.arm == arm) & G.kepoi.isin(both)].copy(); g['qb'] = pd.cut(g.q, [0, .003, .01, .03, .1], labels=['<0.3%', '0.3-1%', '1-3%', '3-10%'])
    for b, x in g.groupby('qb', observed=True):
        L.append('%s mass ratio %-7s n %5d  fit %5.1f%%  screens %5.1f%%  either %5.1f%%' % (arm, b, len(x), 100 * x.fit_fired.mean(), 100 * x.scr_fired.mean(), 100 * (x.fit_fired | x.scr_fired).mean()))
open(out + '/SUMMARY.txt', 'w').write('\n'.join(L) + '\n'); print('\n'.join(L))
