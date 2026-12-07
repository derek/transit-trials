"""Count never-observed stars per group with Wilson 95% ranges; compare TTS-0179's own sectors.json.
Usage (repo root): python searches/TTS-0206/scripts/s02_count.py"""
import json, math, statistics as st
D = 'searches/'
rows = json.load(open(D + 'TTS-0206/data/sectors_all.json'))
def wilson(k, n, z=1.96):
    if n == 0: return (float('nan'),) * 2
    p = k / n; d = 1 + z * z / n; c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return max(0, c - h), min(1, c + h)
out = {'source': 'searches/TTS-0206/data/sectors_all.json', 'groups': {}}
for g in ['TTS-0042', 'TTS-0155', 'TTS-0179', 'TTS-0042+TTS-0155']:
    sel = [r for r in rows if (r['group'] in g.split('+'))]
    meas = [r for r in sel if r['sectors'] is not None]
    k = sum(1 for r in meas if len(r['sectors']) == 0); n = len(meas)
    ns = [len(r['sectors']) for r in meas if r['sectors']]
    lo, hi = wilson(k, n)
    out['groups'][g] = {'stars': len(sel), 'sector_list_read': n, 'never_observed': k,
        'share': k / n if n else None, 'wilson95': [lo, hi],
        'median_sectors_if_observed': st.median(ns) if ns else None,
        'one_or_two_sectors': sum(1 for x in ns if x <= 2)}
old = json.load(open(D + 'TTS-0179/data/sectors.json'))
new = {r['tic']: r['sectors'] for r in rows if r['group'] == 'TTS-0179'}
out['tts0179_agree'] = sum(1 for t in old if sorted(old[t]) == sorted(new.get(t) or []))
out['tts0179_n'] = len(old)
out['tts0179_wilson_11_of_30'] = wilson(11, 30)
json.dump(out, open(D + 'TTS-0206/numbers.json', 'w'), indent=1)
print(json.dumps(out, indent=1))
