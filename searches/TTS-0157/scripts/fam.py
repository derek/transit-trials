import json, numpy as np, sys
from astropy.time import Time
d = json.load(open(sys.argv[1])); S0 = d['solutions']
S = [s for s in S0 if len(s['b_times']) >= 48]   # simulations that reach early 2028
print('solutions', len(S0), 'reaching 2028', len(S))
L = min(len(s['b_times']) for s in S); B = np.array([s['b_times'][:L] for s in S]); P = np.array([s['Pc'] for s in S]); m=np.array([s['m_earth'] for s in S])
fams = [('inside, 9-13 d', 0, 13), ('inside, near 2:1 (13-17 d)', 13, 17), ('inside, near 5:3 (17-20 d)', 17, 20), ('outside, near 4:3 (38-41 d)', 38, 41), ('outside, near 3:2 (44-47 d)', 44, 47), ('outside, near 2:1 (53-61 d)', 53, 61), ('outside, 62-76 d', 62, 76), ('outside, 80-400 d', 80, 401)]
j = 96 - 56
lin = 1703.472778806406 + 29.87136090597421 * 96
out = []
for name, lo, hi in fams:
    k = (P >= lo) & (P < hi)
    if not k.sum(): continue
    off = (B[k, j] - lin) * 24
    out.append(dict(family=name, n=int(k.sum()), mass_earth=[round(float(m[k].min()),1), round(float(m[k].max()),0)], s120_offset_h=[round(float(off.min()),1), round(float(np.median(off)),1), round(float(off.max()),1)]))
    print(out[-1])
json.dump(out, open(sys.argv[1].replace('pred_', 'families_'), 'w'), indent=1)
