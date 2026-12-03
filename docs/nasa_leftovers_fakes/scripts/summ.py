import json, glob, sys, numpy as np
pat = sys.argv[1] if len(sys.argv) > 1 else 'out_TTS-01[3-5]*'
R = [json.loads(l) for f in sorted(glob.glob(pat + '.jsonl')) for l in open(f)]
R = [r for r in R if 'error' not in r]
n = len(R); print('rows', n)
def cnt(lbl, m): print(f'{lbl:55s} {sum(m)}/{n}')
long_ = [r['P'] > r['pmax'] for r in R]
few = [r['n_transits_seen'] < 3 for r in R]
snr = np.array([r['snr'] for r in R])
cnt('planted period longer than the searchable max', long_)
cnt('fewer than 3 dips in the data', few)
for c in (7, 10, 15):
    cnt(f'expected SNR >= {c}', snr >= c)
best = lambda r: max([(v['sde'] or 0) / {'semi':12.0,'coherent':14.86}[m] for m, v in r['modes'].items()] + [0])
above = [best(r) > 1 for r in R]; kept = [any(v['kept'] for v in r['modes'].values()) for r in R]
cnt('score at planted period above cutoff (any mode)', above)
cnt('planted period among kept peaks', kept)
cnt('above cutoff but NOT among kept peaks (slots taken)', [a and not k for a, k in zip(above, kept)])
cnt('SNR>=10 but below cutoff', [s >= 10 and not a for s, a in zip(snr, above)])
k = np.array([r['kept'] for r in R if r['snr'] >= 15 and r['kept'] is not None and np.isfinite(r['kept'])])
print('dip kept after cleaning (SNR>=15):', len(k), 'median', np.round(np.median(k), 2) if len(k) else None, 'quartiles', np.round(np.percentile(k, [25, 75]), 2) if len(k) else None)
print('median noise per 15-min bin (ppm)', round(np.median([r['sd'] for r in R]) * 1e6), ' median span d', round(np.median([r['span'] for r in R]), 1), ' median star radius', round(np.median([r['rad'] for r in R]), 2))
print('median depth ppm', round(np.median([r['depth'] for r in R]) * 1e6))
