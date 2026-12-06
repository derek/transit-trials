"""DIPLO deep_periodic (frozen deep_tests_v9: star density, fit shape, pixels, aperture, LEO-Vetter, hold-out, Gaia flags,
NASA FFI reports, then TRICERATOPS for anything not ruled out) on one giant-sized signal, using the vet record in
data/gates_v10.json and the same SPOC-else-QLP light curve as the search. Each step's checks are appended to
data/deep_TIC.jsonl as it finishes, so a TRICERATOPS step cut off by the time box leaves the earlier steps on record.
Usage: s11_deep.py TIC"""
import sys, json, yaml
sys.path.insert(0, 'scripts')
from transit import pipeline, paths
from transit.outcome import jsonable
import s02_search as S
cal = yaml.safe_load(open(paths.cal_path('deep_tests_v9.yaml')))
tic = int(sys.argv[1])
V = [x for x in json.load(open('data/gates_v10.json')) if x['tic'] == tic and not x['invert']][0]['vet']
L, src = S.load(tic)
out = open(f'data/deep_{tic}.jsonl', 'w')
def prog(name, checks):
    out.write(json.dumps(jsonable(dict(step=name, checks=[c.__dict__ for c in checks])), default=str) + '\n'); out.flush()
    for c in checks: print(name, c.test, c.outcome, str(c.value)[:50], '|', str(c.reason)[:200], flush=True)
checks, det = pipeline.deep_periodic(tic, V, cal, run_triceratops='survivors', L=L, progress=prog)
out.write(json.dumps(jsonable(dict(step='done', verdict=pipeline.overall(checks, cal), skipped=det.get('triceratops_skipped'))), default=str) + '\n')
print('DONE', pipeline.overall(checks, cal), det.get('triceratops_skipped'))
