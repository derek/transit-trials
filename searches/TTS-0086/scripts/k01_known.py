"""TTS-0086 known answer: TIC 441794509 (TGV-87) is in Kostov et al. (2022)'s list of TESS quadruple-star candidates
(VizieR J/ApJS/259/66): pair A 4.668622 d (3.0% deep), pair B 14.785724 d. It is in the north-CVZ list but not in
this slice, and the TESS EB catalogue lists it at 14.8175 d (pair B). Exactly the step-2 search (pair B's eclipses
removed, 0.3-40 d) must find pair A's 4.6686 d (or half / twice it) above the frozen floor; run real and upside-down."""
import sys, os, json
import pandas as pd
sys.path.insert(0, '/home/user/transit-trials/tools')
import s02_search as S
from s04_triage import harmonic, FLOOR
from transit.outcome import jsonable
here = os.path.dirname(os.path.abspath(__file__))
row = pd.read_csv(os.path.join(here, '..', 'data', 'not_yet_searched.csv'))
S.T = row[row.tess_id == 441794509]
PA = 4.668622
out = {}
for inv in (False, True):
    r = S.one((441794509, inv))
    pk = [p for p in r.get('peaks', []) if not harmonic(p['P'], r['P1']) and p['sde'] > FLOOR[p['mode']]]
    hit = [p for p in pk if any(abs(p['P'] / (PA * k) - 1) < 0.01 for k in (0.5, 1, 2))]
    out['null' if inv else 'real'] = dict(error=r.get('error'), peaks=[(round(p['P'], 5), p['mode'], round(p['sde'], 1)) for p in r.get('peaks', [])],
                                          found=bool(hit), best=max([p['sde'] for p in hit], default=None))
json.dump(jsonable(out), open('known_answer.json', 'w'), indent=1); print(json.dumps(jsonable(out), indent=1))
