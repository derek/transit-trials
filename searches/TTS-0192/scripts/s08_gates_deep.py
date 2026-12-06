"""TIC 99146025 coherent peak (P 3.0154 d, SDE 27.4): frozen periodic gates (v8) on real and on the matching upside-down peak list, then the
deep tests (shape fit, pixels, LEO-Vetter, aperture) with TRICERATOPS NOT run here (70 min; recorded unmeasured, see README).
QLP-only star, so the light curve comes from S.load (as in s02), not data.load."""
import sys, json, dataclasses, yaml
sys.path.insert(0, 'scripts')
import gates
from transit import data, periodic, vet as _vet, known as _known, pipeline, paths
from transit.outcome import jsonable
import s02_search as S
tic = 99146025
rows = [json.loads(l) for l in open('data/search.jsonl')]
real = [r for r in rows if r['tic'] == tic and r['mode'] == 'real'][0]
p = [x for x in real['peaks'] if x['mode'] == 'coherent'][0]
L, src = S.load(tic); st = data.star(tic)
kn = _known.for_star(tic)
cal = gates.load('periodic_gates', 8)
base = periodic.prep_base(L, invert=False, star=st); prepped = periodic.prep(L, invert=False, star=st, base=base)
V = _vet.measure(L, st, p, prepped=prepped, invert=False, base=base)
res = gates.evaluate(V, st, kn['tce_periods'], kn['known_periods'], cal)
print('GATES', res.verdict); [print('  ', o) for o in res.outcomes]
cald = yaml.safe_load(open(paths.cal_path('deep_tests_v8.yaml')))
checks, det = pipeline.deep_periodic(tic, V, cald, run_triceratops=False, L=L, st=st)
cd = [dataclasses.asdict(c) for c in checks]
for c in cd: print('CHECK', c['test'], c['outcome'], str(c['value'])[:40], '|', c['cut'], '|', str(c['reason'])[:160], flush=True)
ov = pipeline.overall(checks, cald); print('OVERALL', ov)
json.dump(jsonable(dict(tic=tic, source=src, toolkit=__import__('transit').__version__, V=V, gates=[res.verdict, [list(o) for o in res.outcomes]], checks=cd, details=det, overall=ov)), open('data/deep_99146025.json', 'w'), indent=1, default=str)
