"""TTS-0248 step 1: DIPLO 0.14.0 deep tests (no TRICERATOPS) on the signal DIPLO's own run found, on the light curve
DIPLO builds from the TESS images (NASA has no 2-minute/FFI curve for TIC 106734003). The quick tests stopped at
'Flat outside the dips', so DIPLO's CLI did not run the deep tests; here they are run anyway (information, never a pass).
usage: python3 s01_deep.py <results.json from `diplo TIC106734003 --period 8.1435`> <out.json>"""
import json, sys, yaml
from transit import data, pipeline
from transit.cli import cal_path
res = json.load(open(sys.argv[1]))
V = res['signals'][0]['vet']
dcal = yaml.safe_load(open(cal_path('deep_tests_v14.yaml')))
lcal = yaml.safe_load(open(cal_path('pixel_lightcurve_v1.yaml'))); lcal['_file'] = 'pixel_lightcurve_v1'
tic = 106734003
with data.plan('fallback', lcal):
    L = data.load(tic); st = data.star(tic)
    checks, det = pipeline.deep_periodic(tic, V, dcal, run_triceratops=False, L=L, st=st,
                                         progress=lambda n, cs: print('done', n, flush=True))
out = [dict(test=c.test, outcome=c.outcome, value=c.value, cut=c.cut, reason=c.reason) for c in checks]
json.dump(dict(V=V, checks=out, seconds=det.get('seconds'), star=det.get('star'), pixels=det.get('pixels'),
               fit=det.get('fit')), open(sys.argv[2], 'w'), indent=1, default=str)
for c in out: print(c['outcome'].ljust(10), c['test'].ljust(28), str(c['value'])[:12].ljust(12), c['reason'][:150])
