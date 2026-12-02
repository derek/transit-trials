"""Repeatability: re-run six period ranges with a different random start and compare the best fit found."""
import json, sys
sys.argv = [sys.argv[0], 'searches/TTS-0138/timing/data/times.json', 'all_six', '0.94']
import ttvgrid as g
from multiprocessing import Pool
G = json.load(open('searches/TTS-0157/data/grid_all_six_0.94.json'))
pick = [i for i, b in enumerate(G['bins']) if any(b['lo'] <= p < b['hi'] for p in (14.0, 20.5, 39.5, 56.0, 100.0, 196.0))]
with Pool(4) as p:
    out = p.map(g.run_bin, [('all_six', G['bins'][i]['lo'], G['bins'][i]['hi'], 5000 + i) for i in pick])
res = [dict(lo=round(G['bins'][i]['lo'], 2), hi=round(G['bins'][i]['hi'], 2), best_chi2_first=round(G['bins'][i]['chi2'], 2),
            best_chi2_reseeded=round(o['chi2'], 2), n_fit_first=sum(x[7] < 9.49 for x in G['bins'][i]['good']),
            n_fit_reseeded=sum(x[7] < 9.49 for x in o['good'])) for i, o in zip(pick, out)]
json.dump(res, open('searches/TTS-0157/data/reseed_check.json', 'w'), indent=1)
for r in res: print(r)
