"""Deep tests for TOI-173.01 (TIC 270341214) on SPOC / TESS-SPOC light curves, run although cheap gates failed.

The DIPLO 0.2.0 run (`diplo TIC270341214 --period 29.754 --config full`, output diplo/) measures 3 cheap tests
outside their cutoffs (size over 8 Earth radii, flat-outside-dips, one dip carrying 47% of the signal) and so
stops before the deep tests. Those cheap gates are triage cutoffs for small-planet hunts. This case asks whether a
giant-sized NASA candidate is a planet or something else, so, as for Goliath (TTS-0041) and Outsize (TTS-0114),
the unchanged deep tests (deep_tests_v8) and TRICERATOPS are run anyway. The cheap results are reported as they are.

    python scripts/deep_spoc.py diplo/results.json data/deep_spoc.json
"""
import json, sys
import yaml
from transit import data, pipeline, paths

TIC = 270341214
res = json.load(open(sys.argv[1]))
V = res['signals'][0]['vet']
with open(paths.cal_path('deep_tests_v8.yaml')) as fh:
    dcal = yaml.safe_load(fh)
L = data.load(TIC)
st = data.star(TIC)


def show(name, cks):
    for c in cks:
        print(name, c.test, c.outcome, c.value, (c.reason or '')[:200], flush=True)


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


json.dump(dict(verdict=verdict, why=why, checks=[clean(vars(c)) for c in checks], details=clean(det)),
          open(sys.argv[2], 'w'), indent=1)
print('OVERALL', verdict, why)
