"""H-0180 test: pool the Gaia DR4 edge-on slices, split by Gaia G, share of measured stars that dip at Gaia's period.
Run from the repository root: python3 searches/TTS-0211/scripts/pool.py. Writes data/pooled_stars.csv, data/bins.csv,
data/numbers.json. Only reads saved slice results (no archive calls)."""
import json, math, pandas as pd
SLICES = ['TTS-0152', 'TTS-0169', 'TTS-0170', 'TTS-0172', 'TTS-0173', 'TTS-0174', 'TTS-0175', 'TTS-0176']
RERUN = 'TTS-0180'
EDGES = [-99, 12.0, 12.5, 13.0, 13.5, 14.0, 99]
LABELS = ['<12.0', '12.0-12.5', '12.5-13.0', '13.0-13.5', '13.5-14.0', '>=14.0']
def wilson(k, n, z=1.96):
    if n == 0: return (float('nan'),) * 2
    p = k / n; d = 1 + z * z / n; c = (p + z * z / (2 * n)) / d; h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return max(0, c - h), min(1, c + h)
parts = []
for s in SLICES + [RERUN]:
    d = pd.read_csv(f'searches/{s}/data/stars.csv')[['tic', 'G', 'Tmag', 'gaia_P', 'cls']]; d['slice'] = s; parts.append(d)
A = pd.concat(parts, ignore_index=True)
re = set(A[(A.slice == RERUN) & (A.cls != 'unmeasured')].tic)
# a star re-measured in TTS-0180 takes that result; drop its unmeasured slice row
A = A[~((A.slice != RERUN) & A.tic.isin(re))]
dups = A[A.duplicated('tic', keep=False)]
A = A.drop_duplicates('tic', keep='last')
A['measured'] = A.cls != 'unmeasured'
A['dip'] = A.measured & (A.cls != 'no dips at Gaia period')
A['bin'] = pd.cut(A.G, EDGES, labels=LABELS, right=False)
A.to_csv('searches/TTS-0211/data/pooled_stars.csv', index=False)
rows = []
def tab(D, tag):
    for b in LABELS:
        x = D[D.bin == b]; m = int(x.measured.sum()); k = int(x.dip.sum()); lo, hi = wilson(k, m)
        rows.append(dict(split=tag, bin=b, stars=len(x), measured=m, dip=k, share=round(k / m, 3) if m else None,
                         lo95=round(lo, 3), hi95=round(hi, 3)))
tab(A, 'all')
tab(A[A.slice.isin(['TTS-0152', 'TTS-0169', 'TTS-0170', 'TTS-0172', 'TTS-0173'])], 'SPOC-era slices 1-5')
tab(A[A.slice.isin(['TTS-0174', 'TTS-0175', 'TTS-0176', 'TTS-0180'])], 'QLP-era slices 6-8 + re-run')
B = pd.DataFrame(rows); B.to_csv('searches/TTS-0211/data/bins.csv', index=False)
a = B[B.split == 'all'].set_index('bin')
br, fa = a.loc['<12.0'], a.loc['>=14.0']
small = bool(min(br.measured, fa.measured) < 20)
nonover = bool(fa.lo95 > br.hi95 or br.lo95 > fa.hi95)
direction = 'faint higher' if fa.share > br.share else 'bright higher'
verdict = 'inconclusive' if small else ('held up' if nonover and direction == 'faint higher' else 'did not hold up')
num = dict(stars=len(A), measured=int(A.measured.sum()), unmeasured=int((~A.measured).sum()), dip=int(A.dip.sum()),
           duplicate_rows_across_slices=len(dups), remeasured_in_TTS0180=len(re), brightest=br.to_dict(), faintest=fa.to_dict(),
           ranges_overlap=not nonover, direction=direction, verdict=verdict)
json.dump(num, open('searches/TTS-0211/data/numbers.json', 'w'), indent=1, default=str)
pd.set_option('display.width', 200); print(B.to_string(index=False)); print(json.dumps(num, indent=1, default=str))
