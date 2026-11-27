"""TOI-2267 (TIC 459837008): search + vetting + gates with a given tools/ dir. Prints JSON.
  python3 toi2267_before_after.py TOOLS_DIR
"""
import sys, json
sys.path.insert(0, sys.argv[1])
import gates
from transit import data, periodic, vet
TIC = 459837008
TOI = {'2267.01': 3.495042, '2267.02': 2.034437, '2267.03': 2.289103}     # ExoFOP TOI list via lccache
L = data.load(TIC); st = data.star(TIC, gaia=False)
cal = gates.load('periodic_gates', 5)
pr = periodic.prep(L, star=st)
res = periodic.search(L, st, prepped=pr)
out = dict(sd=pr[2], win=pr[3]['win'], rotation=pr[3]['rotation'], tois={})
rank = {m: [p for p in res['peaks'] if p['mode'] == m] for m in ('semi', 'coherent')}
for k, P in TOI.items():
    hits = [p for p in res['peaks'] if abs(p['P'] / P - 1) < 0.003]
    if not hits:
        out['tois'][k] = dict(found=False); continue
    p = max(hits, key=lambda p: p['sde'])
    V = vet.measure(L, st, p, prepped=pr)
    r = gates.evaluate(V, st, [], [], cal)
    out['tois'][k] = dict(found=True, mode=p['mode'], sde=round(p['sde'], 1), rank_in_mode=rank[p['mode']].index(p) + 1,
                          P=round(V['P'], 5), snr=round(V['snr'], 1), depth_ppm=round(V['depth_ppm']),
                          quality_gates='pass' if all(o == 'pass' for g, o, _, _ in r.outcomes if g not in ('G0b_known', 'G0b_tce')) else
                          [g for g, o, _, _ in r.outcomes if o != 'pass' and g not in ('G0b_known', 'G0b_tce')])
print(json.dumps(out, indent=1, default=float))
