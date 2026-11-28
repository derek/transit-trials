"""Recovery rates from data/inject_v2.csv with Wilson 95% ranges; cutoff = highest SNR of the
upside-down no-transit trials of the same mode (null max), also the fixed 7 used in PROCESS_NOTES.
Writes numbers.json (every number quoted in README.md)."""
import json, numpy as np, pandas as pd
def wilson(k, n, z=1.96):
    if n == 0: return [None, None]
    p = k / n; d = 1 + z * z / n; c = (p + z * z / (2 * n)) / d; h = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return [round(max(0, c - h), 3), round(min(1, c + h), 3)]
import os
C = pd.read_csv('data/check_dr3.csv')
R = pd.read_csv('data/inject_v2.csv') if os.path.exists('data/inject_v2.csv') else None
out = dict(source='searches/TTS-0062/data/inject_v2.csv, data/check_dr3.csv', n_templates=int((C.status == 'ok').sum()))
out['gost_vs_dr3'] = dict(
    dr3_points=int(C.n_dr3.sum()), gost_forecast_looks_in_dr3_span=int(C.gost_dr3.sum()), matched=int(C.matched.sum()),
    frac_forecast_looks_kept=round(C.matched.sum() / C.gost_dr3.sum(), 3), wilson_kept=wilson(C.matched.sum(), C.gost_dr3.sum()),
    frac_dr3_points_forecast=round(1 - C.dr3_not_in_gost.sum() / C.n_dr3.sum(), 3),
    median_keep_frac_per_star=round(float(C.keep_frac.median()), 3), keep_frac_5_95=[round(float(x), 3) for x in C.keep_frac.quantile([.05, .95])],
    median_points=dict(dr3=float(C.n_dr3.median()), gost_after_dr3=float(C.gost_after_dr3.median()),
                       dr4_gost_expected=float((C.n_dr3 + C.gost_after_dr3 * C.keep_frac).median()), dr4_shift=float(2 * C.n_dr3.median())))
tab = []
if R is None:
    out['inject_v2'] = 'unmeasured: fake-transit run did not finish inside the hourly time box'
    json.dump(out, open('numbers.json', 'w'), indent=1); print(json.dumps(out, indent=1)); raise SystemExit
R['n_pts'] = R.n
for mode in ['dr3', 'dr4_shift', 'dr4_gost']:
    M = R[R['mode'] == mode]; null = M[M.depth == 0]; cut = float(null.snr.max())
    for D in sorted(M.depth.unique()):
        for rho, lab in [(1.4, 'Sun-like'), (10.0, 'M dwarf')]:
            X = M[(M.depth == D) & (M.rho == rho)]; n = len(X)
            for name, sel in [('snr_gt_nullmax', X.snr > cut), ('snr_gt_7', X.snr > 7), ('top10_period', X.topk), ('best_period', X.top1),
                              ('snr_gt_nullmax_and_top10', (X.snr > cut) & X.topk)]:
                k = int(sel.sum()); tab.append(dict(mode=mode, depth=D, star=lab, n=n, metric=name, k=k, frac=round(k / n, 3), wilson95=wilson(k, n)))
        tab.append(dict(mode=mode, depth=D, star='all', n=int((M.depth == D).sum()), metric='median_points', k=None, frac=float(M[M.depth == D].n_pts.median()), wilson95=None))
        tab.append(dict(mode=mode, depth=D, star='all', n=int((M.depth == D).sum()), metric='median_in_transit_points', k=None, frac=float(M[M.depth == D].true_nin.median()), wilson95=None))
    out.setdefault('null_max_snr', {})[mode] = round(cut, 2)
    out.setdefault('null_99pct_snr', {})[mode] = round(float(null.snr.quantile(.99)), 2)
out['table'] = tab
json.dump(out, open('numbers.json', 'w'), indent=1)
T = pd.DataFrame(tab); T = T[T.metric.isin(['snr_gt_nullmax', 'snr_gt_7', 'top10_period', 'snr_gt_nullmax_and_top10'])]
T['s'] = T.apply(lambda r: f"{r.k}/{r.n} ({r.wilson95[0]:.2f}-{r.wilson95[1]:.2f})", axis=1)
print(json.dumps({k: v for k, v in out.items() if k != 'table'}, indent=1))
print(T.pivot_table(index=['depth', 'star', 'metric'], columns='mode', values='s', aggfunc='first').to_string())
