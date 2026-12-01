"""Deep tests for TIC 358943696.01 on QLP light curves, run although the cheap size gate failed.

The DIPLO 0.1.0 single-star run (run_qlp.py, output diplo-qlp/) stops at the cheap gate G3 (Rp < 8 Earth radii),
a triage cutoff for the small-planet hunts. This case asks a different question (is a giant-sized dip a planet,
a brown dwarf or a small star?), so, as for Goliath (TTS-0041), the unchanged deep tests are run anyway:
pipeline.deep_periodic with deep_tests_v8 and TRICERATOPS always on. The G3 failure is reported as it is.

    python searches/TTS-0114/scripts/deep_qlp.py diplo-qlp/results.json OUT.json
"""
import json, sys, os, runpy
import yaml
from transit import data, pipeline, paths

here = os.path.dirname(os.path.abspath(__file__))
load_qlp = runpy.run_path(os.path.join(here, 'qlp_load.py'))['load_qlp']
res = json.load(open(sys.argv[1]))
V = res['signals'][0]['vet']
with open(paths.cal_path('deep_tests_v8.yaml')) as fh:
    dcal = yaml.safe_load(fh)
L = load_qlp(358943696)
st = data.star(358943696)


def show(name, cks):
    for c in cks:
        print(name, c.test, c.outcome, c.value, c.reason[:200] if c.reason else '', flush=True)


checks, det = pipeline.deep_periodic(358943696, V, dcal, run_triceratops=True, L=L, st=st, progress=show)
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
