"""TIC 99146025 (Gaia-TROI-01004): the DIPLO search finds a strong 3.0148 d dip (SDE 273) that is not Gaia's 28.09 d. Odd vs even depth,
depth half a cycle away (secondary) and the number of transits, at the peak period (P, t0, duration from data/search.jsonl real row)."""
import sys, json, numpy as np
sys.path.insert(0, 'scripts')
from transit import periodic, data
import s02_search as S
pk = [json.loads(l) for l in open('data/search.jsonl')]
pk = [r for r in pk if r['tic'] == 99146025 and r['mode'] == 'real'][0]['peaks']; pk=[p for p in pk if p['mode']=='coherent'][0]
P, t0, D = pk['P'], pk['t0'], pk['dur']
L, src = S.load(99146025); st = data.star(99146025, gaia=False)
t, f, sd, info = periodic.prep(L, invert=False, star=st)
sig = np.std(f)
def dep(mask):
    n = int(mask.sum()); return (1 - np.median(f[mask])) * 1e6, sig / np.sqrt(max(n, 1)) * 1e6, n
for name, P_ in (('P', P), ('2P', 2 * P)):
    ph = ((t - t0) / P_ + 0.5) % 1 - 0.5; ins = np.abs(ph) * P_ < D / 2
    cyc = np.floor((t - t0) / P_ + 0.5).astype(int)
    out = {'period': P_, 'all': dep(ins)}
    if name == 'P':
        out['odd'] = dep(ins & (cyc % 2 == 1)); out['even'] = dep(ins & (cyc % 2 == 0))
        out['secondary_half_cycle'] = dep(np.abs(((t - t0) / P_ % 1) - 0.5) * P_ < D / 2)
        out['n_cycles_with_dip_points'] = int(len(np.unique(cyc[ins])))
    else:
        h = dep(ins & (np.abs(ph) * P_ < D / 2)); out['primary_at_0'] = dep(ins)
        ph2 = ((t - t0 - P) / P_ + 0.5) % 1 - 0.5; out['second_eclipse_at_P'] = dep(np.abs(ph2) * P_ < D / 2)
    print(name, json.dumps(out, default=float))
