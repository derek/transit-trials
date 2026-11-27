"""Re-derive TIC 38699429.01's TRICERATOPS numbers from the two raw run logs.

    python3 cases/TIC38699429/scripts/fpp_adjusted.py

Reads data/triceratops_run1.txt and run2.txt (the "FPP .. NFPP .." line and the scenario table printed
after it) and writes data/fpp_adjusted.json in the same layout the other cases use.

The pixel tests put the dip on the target and give the neighbours no share of it, so the nearby-star
scenarios (NTP, NEB, NEBx2P) are removed and the rest renormalised. The logs list only the top 8
scenarios (99.5-99.7% of the probability), so the unlisted remainder is counted as false positive:
the adjusted FPP is an upper bound.
"""
import json
import os

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NEARBY = {'NTP', 'NEB', 'NEBx2P'}
PLANET = {'TP', 'PTP', 'DTP'}


def parse(path):
    lines = open(path, encoding='utf-8').read().split('\n')
    i = next(k for k, l in enumerate(lines) if l.startswith('FPP '))
    w = lines[i].split()
    rows = [l.split() for l in lines[i + 2:] if len(l.split()) == 4 and l.split()[0].isdigit()]
    return float(w[1]), float(w[3]), [(r[1], r[2], float(r[3])) for r in rows]


out = {'fpp_raw': [], 'nfpp_raw': [], 'fpp_adjusted': [], 'listed_probability': [],
       'removed_scenarios': sorted(NEARBY), 'nfpp_adjusted': [],
       'sources': ['data/triceratops_run1.txt', 'data/triceratops_run2.txt'],
       'method': 'nearby-star scenarios removed (pixel tests); unlisted scenarios counted as false positives, so adjusted FPP is an upper bound'}
for src in out['sources']:
    fpp, nfpp, rows = parse(os.path.join(HERE, src))
    listed = sum(p for _, _, p in rows)
    unlisted = max(0.0, 1.0 - listed)
    kept = [(s, p) for _, s, p in rows if s not in NEARBY]
    planet = sum(p for s, p in kept if s in PLANET)
    total = sum(p for _, p in kept) + unlisted
    out['fpp_raw'].append(fpp)
    out['nfpp_raw'].append(nfpp)
    out['listed_probability'].append(listed)
    out['fpp_adjusted'].append(1.0 - planet / total)
    out['nfpp_adjusted'].append(0.0)
with open(os.path.join(HERE, 'data', 'fpp_adjusted.json'), 'w', encoding='utf-8') as fh:
    json.dump(out, fh, indent=1)
print(json.dumps(out, indent=1))
