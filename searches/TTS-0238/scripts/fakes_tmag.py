"""TTS-0238: planted-fake found fraction per TESS-magnitude bin (0.5 mag), against this sample's cutoff (data/numbers.json),
Wilson 95% ranges; bins under 1 in 4 = stars too faint (or too noisy) to tell (runbook section 2).
  python3 scripts/fakes_tmag.py -> data/fakes_by_tmag.json"""
import glob, json, math
from transit import data
def wilson(k, n, z=1.96):
    if n == 0: return (0, 1)
    p = k / n; d = 1 + z * z / n; c = p + z * z / (2 * n); h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return (round((c - h) / d, 3), round((c + h) / d, 3))
cut = json.load(open('data/numbers.json'))['cutoffs']
R = [json.loads(l) for f in sorted(glob.glob('work/run/inject_*.jsonl')) for l in open(f)]
R = [r for r in R if 'error' not in r]
tm = {t: data.star(t, gaia=False).get('tmag') for t in {r['tic'] for r in R}}
bins = {}
for r in R:
    b = math.floor(tm[r['tic']] * 2) / 2; k = f'{b:.1f}-{b + 0.5:.1f}'
    e = bins.setdefault(k, dict(planted=0, found=0, stars=set()))
    e['planted'] += 1; e['stars'].add(r['tic'])
    e['found'] += bool(r.get('matched') and r['sde'] > cut.get(r['mode'], 1e9))
out = {k: dict(planted=v['planted'], found=v['found'], found_95=wilson(v['found'], v['planted']), stars=sorted(v['stars']),
               too_faint_to_tell=v['found'] < v['planted'] / 4) for k, v in sorted(bins.items())}
out['_tmag'] = {str(k): v for k, v in tm.items()}
json.dump(out, open('data/fakes_by_tmag.json', 'w'), indent=1, default=float); print(json.dumps(out, indent=1, default=float))
