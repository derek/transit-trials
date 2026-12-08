"""DIPLO deep_periodic (newest deep_tests file) on the one signal that passed every cheap gate, WITHOUT TRICERATOPS (hourly rule 5).
Light curve: the same one the search used (data.load). Usage: python3 scripts/s11_deep.py TIC P  -> data/deep_TIC.jsonl"""
import sys, json, yaml, glob
import gates
from transit import pipeline, paths, data
from transit.outcome import jsonable
tic, P = int(sys.argv[1]), float(sys.argv[2])
cal = yaml.safe_load(open(paths.cal_path(sys.argv[3] if len(sys.argv) > 3 else 'deep_tests_v13.yaml')))
V = [r for r in map(json.loads, open('work/run/triage.jsonl')) if r['tic'] == tic and 'vet' in r and abs(r['vet']['P'] / P - 1) < 1e-4][0]['vet']
L = data.load(tic)
out = open(f'data/deep_{tic}.jsonl', 'w')
def prog(name, checks):
    out.write(json.dumps(jsonable(dict(step=name, checks=[c.__dict__ for c in checks])), default=str) + '\n'); out.flush()
    for c in checks: print(name, c.test, c.outcome, str(c.value)[:50], '|', str(c.reason)[:200], flush=True)
checks, det = pipeline.deep_periodic(tic, V, cal, run_triceratops=False, L=L, progress=prog)
out.write(json.dumps(jsonable(dict(step='done', verdict=pipeline.overall(checks, cal), skipped=det.get('triceratops_skipped'))), default=str) + '\n')
print('DONE', pipeline.overall(checks, cal), det.get('triceratops_skipped'))
