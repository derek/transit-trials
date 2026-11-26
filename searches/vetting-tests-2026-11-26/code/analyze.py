import sys, json, math, hashlib, datetime, numpy as np, pandas as pd, yaml
from scipy.stats import fisher_exact
import score as S
STAGE = sys.argv[1]            # 'dev' -> set thresholds and report dev ; 'holdout' -> score frozen thresholds on holdout
OUT = '/mnt/project-files/discovery-vetting-tests/'
df, o = S.outcomes(S.load())
pl = df.label == 1; fp = df.subtype.isin(['off_target', 'on_target_or_eb', 'fp_unspecified'])
dev = df.split == 'dev'; ho = df.split == 'holdout'
thr_file = OUT + 'prereg/03_thresholds.yaml'
if STAGE == 'dev':
    thr = {n: S.dev_threshold(df.loc[dev & pl, c]) for n, c in S.CONT.items()}
    # N5 cut applies to z among planets with M2 > 0.08 too: budget on the combined rule
    z = df.loc[dev & pl, 'ell_z'].where(df.loc[dev & pl, 'ell_M2'] > 0.08)
    vv = np.sort(z.dropna().values); nmeas = df.loc[dev & pl, 'ell_z'].notna().sum(); k = int(0.02 * nmeas)
    thr['N5_ellipsoidal_mass'] = float(vv[len(vv) - 1 - k]) if len(vv) > k else 3.0
    thr = {k2: (round(v, 4) if v == v else None) for k2, v in thr.items()}
    txt = ('# Frozen %s UTC from the DEV half only (loosest cut with dev planet loss <= 2%%).\n' % datetime.datetime.utcnow().strftime('%Y-%m-%d %H:%M')
           + yaml.safe_dump(thr, sort_keys=False))
    open(thr_file, 'w').write(txt)
    with open(OUT + 'prereg/HASHES.txt', 'a') as fh:
        fh.write('%s  03_thresholds.yaml\n%s\n' % (hashlib.sha256(txt.encode()).hexdigest(), datetime.datetime.utcnow()))
thr = yaml.safe_load(open(thr_file))
o = S.apply_cont(df, o, thr)
NEW = [c for c in o.columns if c.startswith('N')]
sel = dev if STAGE == 'dev' else ho
def rate(col, mask):
    v = o.loc[mask, col]; n = (v != 'unmeasured').sum(); k = (v == 'fail').sum()
    return k, n
rows = []
anyE = (o[S.ESTABLISHED] == 'fail').any(axis=1)
anyB = (o[[c for c in S.ESTABLISHED if c not in S.LOSSY]] == 'fail').any(axis=1)
for col in S.ESTABLISHED + ['E_size8'] + NEW:
    r = dict(test=col)
    for nm, m in [('planet', pl), ('fp', fp), ('off_target', df.subtype == 'off_target'), ('on_target_or_eb', df.subtype == 'on_target_or_eb'),
                  ('fp_unspecified', df.subtype == 'fp_unspecified'), ('false_alarm', df.subtype == 'false_alarm'), ('fp_gap', fp & ~anyE), ('fp_gapB', fp & ~anyB)]:
        k, n = rate(col, sel & m); r[nm + '_fail'] = k; r[nm + '_n'] = n
    rows.append(r)
T = pd.DataFrame(rows)
T['planet_loss_%'] = (100 * T.planet_fail / T.planet_n).round(1); T['fp_catch_%'] = (100 * T.fp_fail / T.fp_n).round(1)
T.to_csv(OUT + f'results/test_table_{STAGE}.csv', index=False)
print(T[['test', 'planet_fail', 'planet_n', 'planet_loss_%', 'fp_fail', 'fp_n', 'fp_catch_%', 'off_target_fail', 'on_target_or_eb_fail', 'fp_gap_fail', 'fp_gap_n', 'fp_gapB_fail', 'fp_gapB_n']].to_string())
# combined
for nm, m in [('planet', pl), ('fp', fp), ('off_target', df.subtype == 'off_target'), ('on_target_or_eb', df.subtype == 'on_target_or_eb'), ('fp_unspecified', df.subtype == 'fp_unspecified')]:
    mm = sel & m; print(f'{nm}: fail any established (A) {anyE[mm].sum()}/{mm.sum()}   baseline B {anyB[mm].sum()}/{mm.sum()}')
# adoption criteria
res = {}
for base_name, base in [('A', anyE), ('B', anyB)]:
  for col in NEW:
    a_k, a_n = rate(col, sel & pl)
    caught = sel & fp & base; gap = sel & fp & ~base
    b_k, b_n = rate(col, caught); c_k, c_n = rate(col, gap)
    pb = fisher_exact([[b_k, b_n - b_k], [a_k, a_n - a_k]], alternative='greater')[1] if b_n and a_n else np.nan
    pc = fisher_exact([[c_k, c_n - c_k], [a_k, a_n - a_k]], alternative='greater')[1] if c_n and a_n else np.nan
    lo, hi = S.ci(a_k, a_n)
    res[col + '|' + base_name] = dict(planet_loss=f'{a_k}/{a_n}', planet_loss_pct=round(100 * a_k / a_n, 2) if a_n else None, planet_loss_hi95=round(100 * hi, 2) if a_n else None,
                    caught_fp_fail=f'{b_k}/{b_n}', p_agree=pb, gap_fp_fail=f'{c_k}/{c_n}', p_extra=pc)
R = pd.DataFrame(res).T; print(R.to_string())
R.to_csv(OUT + f'results/adoption_{STAGE}.csv')
df.assign(**{c: o[c] for c in o.columns}).drop(columns=['per_sector', 'eb', 'season_snr']).to_csv(f'/tmp/vt/data/merged_{STAGE}.csv', index=False)

# ---- criterion (d): is the extra catch just faintness/crowding? compare gap-FP fail count with the count expected
# if each gap FP failed at the planet fail rate of its own (Tmag, CROWDSAP) bin. Poisson-binomial by simulation.
rng = np.random.default_rng(42)
tb = pd.cut(df.Tmag, [-9, 9, 10, 11, 12, 13, 99]); cb = pd.cut(df.crowd_med.fillna(1.0), [-1, 0.8, 0.95, 0.99, 2])
df['_bin'] = tb.astype(str) + '|' + cb.astype(str)
dres = {}
for base_name, base in [('A', anyE), ('B', anyB)]:
  for col in NEW:
    meas = o[col] != 'unmeasured'
    P = df[sel & pl & meas].groupby('_bin').apply(lambda g: (o.loc[g.index, col] == 'fail').mean())
    allp = (o.loc[sel & pl & meas, col] == 'fail').mean()
    gap = sel & fp & ~base & meas
    p = df.loc[gap, '_bin'].map(P).fillna(allp).values
    obs = int((o.loc[gap, col] == 'fail').sum())
    sim = (rng.random((20000, len(p))) < p).sum(1) if len(p) else np.zeros(1)
    dres[col + '|' + base_name] = dict(gap_fp_measured=int(gap.sum()), observed_fail=obs, expected_if_planet_like=round(float(p.sum()), 2),
                     p_matched=float((sim >= obs).mean()) if len(p) else np.nan)
Dm = pd.DataFrame(dres).T; print(Dm.to_string()); Dm.to_csv(OUT + f'results/matched_{STAGE}.csv')

# ---- N2a chance-match null: give each TOI the period of a random other TOI in the same split (100 shuffles)
cnt = []
idx = df.index[sel & df.eb.apply(lambda e: isinstance(e, list))]
Ps = df.loc[idx, 'P'].values
for k in range(100):
    perm = rng.permutation(Ps); n = 0
    for i, Pp in zip(idx, perm):
        a, b = S.eb_match(df.loc[i], P=Pp); n += (a == 'fail')
    cnt.append(n)
real = int((o.loc[idx, 'N2a_gaia_eb_neighbour'] == 'fail').sum())
print(f'N2a: real matches {real} of {len(idx)}; shuffled-period matches mean {np.mean(cnt):.2f}, max {max(cnt)}')
json.dump(dict(real=real, n=len(idx), null_mean=float(np.mean(cnt)), null_max=int(max(cnt)), null_counts=cnt), open(OUT + f'results/n2a_null_{STAGE}.json', 'w'))
