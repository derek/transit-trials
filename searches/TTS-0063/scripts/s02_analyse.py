"""Recovery rates from data/inject_v3.jsonl with Wilson 95% ranges, for all trials and split by Gaia G (< 17 vs >= 17).
Cutoff = highest SNR among the upside-down depth-0 trials of the same mode (null max; same code path as planted
trials), plus the fixed SNR 7 used in discovery-gaia-dr4/PROCESS_NOTES.md. Writes numbers.json (every number in README)."""
import json, os, numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(os.path.join(HERE, '..'))
def wilson(k, n, z=1.96):
    if n == 0: return [None, None]
    p = k / n; d = 1 + z * z / n; c = (p + z * z / (2 * n)) / d; h = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return [round(max(0, c - h), 3), round(min(1, c + h), 3)]
R = pd.read_json('data/inject_v3.jsonl.gz', lines=True)   # s01 writes data/inject_v3.jsonl; gzip -9 after the run
out = dict(source='searches/TTS-0063/data/inject_v3.jsonl.gz', n_trials=len(R),
           trials_per_mode_depth=R.groupby(['mode', 'depth']).size().astype(int).unstack().to_dict())
MODES = [m for m in ['dr3', 'dr4_shift', 'dr4_gost'] if m in set(R['mode'])]
tab = []
for mode in MODES:
    M = R[R['mode'] == mode]; null = M[M.depth == 0]; cut = float(null.snr.max())
    out.setdefault('null_max_snr', {})[mode] = round(cut, 2)
    out.setdefault('null_99pct_snr', {})[mode] = round(float(null.snr.quantile(.99)), 2)
    out.setdefault('null_n', {})[mode] = int(len(null))
    out.setdefault('null_above_7', {})[mode] = int((null.snr > 7).sum())
    for D in sorted(M.depth.unique()):
        for gb in ['all', 'G<17', 'G>=17']:
            X = M[M.depth == D] if gb == 'all' else M[(M.depth == D) & (M.gbin == gb)]; n = len(X)
            for name, sel in [('snr_gt_nullmax', X.snr > cut), ('snr_gt_7', X.snr > 7), ('top10_period', X.topk),
                              ('best_period', X.top1), ('snr_gt_nullmax_and_top10', (X.snr > cut) & X.topk)]:
                k = int(sel.sum()); tab.append(dict(mode=mode, depth=D, gbin=gb, n=n, metric=name, k=k, frac=round(k / n, 3) if n else None, wilson95=wilson(k, n)))
            tab.append(dict(mode=mode, depth=D, gbin=gb, n=n, metric='median_points', k=None, frac=float(X.n.median()), wilson95=None))
            tab.append(dict(mode=mode, depth=D, gbin=gb, n=n, metric='median_in_transit_points', k=None, frac=float(X.true_nin.median()), wilson95=None))
out['table'] = tab
json.dump(out, open('numbers.json', 'w'), indent=1)
T = pd.DataFrame(tab); T = T[T.metric.isin(['snr_gt_nullmax', 'snr_gt_7', 'snr_gt_nullmax_and_top10'])]
T['s'] = T.apply(lambda r: f"{r.k}/{r.n} ({r.wilson95[0]:.2f}-{r.wilson95[1]:.2f})", axis=1)
print(json.dumps({k: v for k, v in out.items() if k != 'table'}, indent=1))
print(T.pivot_table(index=['depth', 'gbin', 'metric'], columns='mode', values='s', aggfunc='first')[MODES].to_string())
P = pd.DataFrame(tab); print(P[P.metric.isin(['median_points', 'median_in_transit_points']) & (P.gbin != 'all')].pivot_table(index=['metric', 'gbin', 'depth'], columns='mode', values='frac')[MODES].to_string())
