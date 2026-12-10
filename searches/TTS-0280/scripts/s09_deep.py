"""Deep tests (star density, fit shape, pixels, LEO-Vetter) on the TIC 210523180 lead at 4.2739 d, TRICERATOPS off
(about 70 min, does not fit the hour: recorded as unmeasured). Same light curve as the search (QLP via s02 loader)."""
import json, sys
sys.path.insert(0, 'scripts')
import gates
from transit import pipeline
from transit.outcome import jsonable
import s02_search as S
V_DEEP = int(sys.argv[1]); tic = 210523180
G = [g for g in json.load(open('data/gates_v9.json')) if g['tic'] == tic and not g['invert']]
V = max(G, key=lambda g: g['peak']['sde'])['vet']
L, src = S.load(tic); st = pipeline.data.star(tic)
checks, details = pipeline.deep_periodic(tic, V, gates.load('deep_tests', V_DEEP), run_triceratops=False, L=L, st=st,
                                         progress=lambda name, c: print('step', name, c, flush=True))
json.dump(jsonable(dict(checks=checks, details=details)), open('data/deep_210523180_rerun.json', 'w'), indent=1, default=str)
for c in checks: print(c)
