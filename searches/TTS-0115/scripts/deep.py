"""Full deep tests (toolkit pipeline.deep_periodic: shape fit, pixels, LEO-Vetter, TRICERATOPS if it survives, Gaia,
NASA full-frame report) on one survivor. Ported from searches/TTS-0092/scripts/deep.py to the installed DIPLO package;
current frozen cutoffs deep_tests_v8.   python3 deep.py TIC P  -> out/deep_TIC.json"""
import sys, os, json, yaml, dataclasses
import transit
from transit import pipeline, paths
from transit.outcome import jsonable
tic, P = int(sys.argv[1]), float(sys.argv[2])
V = None
for l in open('run/triage.jsonl'):
    r = json.loads(l)
    if r.get('tic') == tic and 'vet' in r and abs(r['vet']['P'] / P - 1) < 1e-4 and not r.get('invert') and not r.get('dup_of'):
        V = r['vet']
cal = yaml.safe_load(open(paths.cal_path('deep_tests_v8.yaml')))
checks, det = pipeline.deep_periodic(tic, V, cal)
ov = pipeline.overall(checks, cal)
os.makedirs('out', exist_ok=True)
checks_d = [dataclasses.asdict(c) for c in checks]
for c in checks_d: print('CHECK', c['test'], c['outcome'], str(c['value'])[:40], '|', c['cut'], '|', str(c['reason'])[:200], flush=True)
json.dump(jsonable(dict(tic=tic, toolkit=transit.__version__, V=V, checks=checks_d, details=det, overall=ov)),
          open(f'out/deep_{tic}.json', 'w'), indent=1, default=str)
print('OVERALL', ov)
