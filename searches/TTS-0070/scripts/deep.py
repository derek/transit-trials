"""Deep tests (pixels, fit, LEO-Vetter, TRICERATOPS, Gaia, NASA FFI report...) on one survivor.
  python3 deep.py TIC P  -> out/deep_TIC.json"""
import sys, os, json, yaml
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import mastpatch
sys.path.insert(0, os.environ['TT_TOOLS'])
from transit import pipeline
from transit.outcome import jsonable
tic, P = int(sys.argv[1]), float(sys.argv[2])
V = None
for l in open('run/triage.jsonl'):
    r = json.loads(l)
    if r.get('tic') == tic and 'vet' in r and abs(r['vet']['P'] / P - 1) < 1e-4 and r.get('verdict') == 'PASS':
        V = r['vet']
cal = yaml.safe_load(open(os.path.join(os.environ['TT_TOOLS'], '..', 'calibration', 'deep_tests_v6.yaml')))
checks, det = pipeline.deep_periodic(tic, V, cal)
ov = pipeline.overall(checks, cal)
os.makedirs('out', exist_ok=True)
import dataclasses
checks_d = [dataclasses.asdict(c) for c in checks]
for c in checks_d: print('CHECK', c['test'], c['outcome'], str(c['value'])[:40], '|', c['cut'], '|', str(c['reason'])[:200], flush=True)
json.dump(jsonable(dict(tic=tic, V=V, checks=checks_d, details=det, overall=ov)), open(f'out/deep_{tic}.json', 'w'), indent=1, default=str)
print('OVERALL', ov)
