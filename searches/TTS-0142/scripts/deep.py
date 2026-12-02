"""Deep tests for TOI-4505.01 (TIC 150299840), run although two quick tests are outside their cutoffs.

The DIPLO 0.2.0 single-star run (`diplo TIC150299840 --period 19.472 --config full`, output diplo/) stops after the
quick tests: the planet-size triage cutoff (under 8 Earth radii, built for small-planet hunts) and the flatness test
(the star pulsates) are outside their cutoffs. This case asks whether a giant-sized dip is a planet or a star, so, as
for Goliath (TTS-0041) and Outsize (TTS-0114), the unchanged deep tests are run anyway: pipeline.deep_periodic with
deep_tests_v8 and TRICERATOPS always on. The two quick-test results are reported as they are.

    NUMBA_NUM_THREADS=1 python searches/TTS-0142/scripts/deep.py searches/TTS-0142/diplo/results.json searches/TTS-0142/data/deep.json
"""
import json, sys
import yaml
from transit import data, pipeline, paths

TIC = 150299840
res = json.load(open(sys.argv[1]))
V = res['signals'][0]['vet']
with open(paths.cal_path('deep_tests_v8.yaml')) as fh:
    dcal = yaml.safe_load(fh)
L = data.load(TIC)          # the same light curves the CLI run used
st = data.star(TIC)


def show(name, cks):
    for c in cks:
        print(name, c.test, c.outcome, c.value, (c.reason or '')[:300], flush=True)


checks, det = pipeline.deep_periodic(TIC, V, dcal, run_triceratops=True, L=L, st=st, progress=show)
verdict, why = pipeline.overall(checks, dcal)


def clean(o):
    if isinstance(o, dict):
        return {str(k): clean(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [clean(v) for v in o]
    try:
        json.dumps(o); return o
    except TypeError:
        return float(o) if hasattr(o, '__float__') else str(o)


out = dict(verdict=verdict, why=why, checks=[clean(vars(c)) for c in checks], details=clean(det))
json.dump(out, open(sys.argv[2], 'w'), indent=1)
print('OVERALL', verdict, why)
