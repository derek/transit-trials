"""TIC 233683153: toolkit single-dip search (transit.single, 2-15 h boxes, SES > 5) on every TESS-SPOC sector,
real (dips) and upside-down (bumps, the null), identical steps; then metrics for every event with SES > 7.
   python3 searches/TTS-0131/scripts/s01_star.py   -> data/star.json"""
import os, json
import numpy as np
from transit import data, single, known
from transit.outcome import jsonable
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TIC = 233683153
L = data.load(TIC); g = data.good(L)
rec = dict(tic=TIC, sectors=sorted(int(s) for s in np.unique(L['s'][g])))
rec['cams'] = {int(s): int(L['cam'][L['s'] == s][0]) for s in rec['sectors']}
rec['n_good'] = int(g.sum())
rec['star'] = data.star(TIC, gaia=False)
kn = known.for_star(TIC); rec['known'] = kn
rec['dip'] = single.search(L, 1, thr=5.0)
rec['inv'] = single.search(L, -1, thr=5.0)
rec['metrics'] = []
for sign, key in ((1, 'dip'), (-1, 'inv')):
    for e in rec[key]:
        if e[3] > 7:
            rec['metrics'].append(dict(sign=sign, event=e, m=single.metrics(L, e[0], e[1], sign)))
json.dump(jsonable(rec), open(os.path.join(HERE, 'data', 'star.json'), 'w'), indent=1, default=str)
print('sectors', rec['sectors']); print('dips', [e for e in rec['dip'] if e[3] > 7]); print('inv', [e for e in rec['inv'] if e[3] > 7])
