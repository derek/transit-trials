"""TTS-0287 step 4: for each neighbour the blind velocity search called a 'signal', is the period already in Gaia's own orbit tables (the neighbour's, and the orbit star's)?
A neighbour whose best period matches its own Gaia orbit is a known-answer check of the search; one whose period matches the ORBIT STAR's would point to blending.
Writes data/signals.json."""
import json, sys, collections
sys.path.insert(0, 'searches/TTS-0287/scripts')
from common import tap, f
res = json.load(open('searches/TTS-0287/data/rv_search.json')); pairs = json.load(open('searches/TTS-0287/data/neigh_real.json'))['pairs']
sig = [s for s, r in res.items() if r.get('verdict') == 'signal']
byn = collections.defaultdict(list)
for p in pairs: byn[p['n_id']].append(p)
ms = {p['m_id'] for s in sig for p in byn[s]}; inl = '(' + ','.join(sorted(set(sig) | ms)) + ')'
per = collections.defaultdict(list)
for tt in ('nss_two_body_orbit', 'nss_multiple_orbits'):
    for r in tap(f"SELECT source_id,solution_type,period FROM gaiadr4.{tt} WHERE source_id IN {inl}")[0]:
        if f(r['period']): per[r['source_id']].append((tt[4:7], round(f(r['period']), 2)))
ruwe = {r['source_id']: r['ruwe'] for r in tap(f"SELECT source_id,ruwe FROM gaiadr4.gaia_source WHERE source_id IN {inl}")[0]}
out = []
for s in sig:
    r = res[s]
    for p in byn[s]:
        out.append(dict(n_id=s, m_id=p['m_id'], sep=p['sep_arcsec'], n_g=p['n_g'], dist=p['dist_pc'], period=r['best_period'], explained=r['explained'], p=r['p'], nvis=r['n'], n_nss=per.get(s, []), m_nss=per.get(p['m_id'], []), ruwe=ruwe.get(s)))
json.dump(out, open('searches/TTS-0287/data/signals.json', 'w'), indent=1)
close = lambda a, b: abs(a - b) / max(a, b) <= 0.15
match = [o for o in out if any(close(o['period'], q[1]) for q in o['n_nss'])]
print(len(sig), 'signal neighbours;', len(match), 'match their own Gaia orbit period;', sum(1 for o in out if not o['n_nss']), 'not in Gaia orbit tables;', sum(any(close(o['period'], q[1]) for q in o['m_nss']) for o in out), 'match the orbit star period')
