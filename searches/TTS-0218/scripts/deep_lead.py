"""TTS-0218: DIPLO deep_periodic on the one old signal that now passes every cheap test except "already a SPOC TCE"
(TIC 150390490, 1.247 d), with the newest deep tests shipped in DIPLO 0.9.0 (deep_tests_v12): star density, fit shape,
pixels, aperture, LEO-Vetter, hold-out, Gaia flags, NASA FFI reports. TRICERATOPS is NOT run (runbook rule 5: it does not
fit an hourly run); it is recorded as unmeasured and queued. Same light curve as the search (data.load, TESS-SPOC via lccache).
Adapted from searches/TTS-0204/scripts/s11_deep.py.   cd work && python3 ../scripts/deep_lead.py TIC P"""
import sys, json, yaml
from transit import pipeline, paths, data
from transit.outcome import jsonable
import gates
gates.load('periodic_gates', 10)
cal = yaml.safe_load(open(paths.cal_path('deep_tests_v12.yaml')))
tic, P = int(sys.argv[1]), float(sys.argv[2])
T = [json.loads(l) for l in open('run/triage.jsonl')]
V = max((r for r in T if r['tic'] == tic and 'vet' in r and abs(r['vet']['P'] / P - 1) < 0.01), key=lambda r: r['vet']['sde'])['vet']
L = data.load(tic)
out = open(f'deep_{tic}.jsonl', 'w')
def prog(name, checks):
    out.write(json.dumps(jsonable(dict(step=name, checks=[c.__dict__ for c in checks])), default=str) + '\n'); out.flush()
    for c in checks: print(name, c.test, c.outcome, str(c.value)[:60], '|', str(c.reason)[:220], flush=True)
checks, det = pipeline.deep_periodic(tic, V, cal, run_triceratops=False, L=L, progress=prog)
out.write(json.dumps(jsonable(dict(step='done', verdict=pipeline.overall(checks, cal), skipped=det.get('triceratops_skipped'))), default=str) + '\n')
print('DONE', pipeline.overall(checks, cal), det.get('triceratops_skipped'))
