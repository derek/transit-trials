"""SUPPLEMENTARY (information only) deep tests for TOI-2670.01 (TIC 190721237), run although the cheap size gate failed.

The TIC gives this star no mass, so in the standard run (deep.py) the density test, LEO-Vetter and
TRICERATOPS could not work (TRICERATOPS returned the same uniform answer, FPP 0.80, in all 20 runs). This copy
fills in a mass of 1.12 solar masses from the CHIRON spectrum (log g 4.20) and the TIC radius, so those tests can
run. It is not the standard method and its results never set the tier; they are shown as information only.

The DIPLO 0.2.0 single-star run (`diplo TIC190721237 --period 12.928 --config full`, output diplo/) stops at
the cheap gate G3 (Rp < 8 Earth radii), a triage cutoff for small-planet hunts. This case asks whether a
giant-sized dip is a planet or a star, so, as for Goliath (TTS-0041) and Outsize (TTS-0114), the unchanged deep
tests are run anyway: pipeline.deep_periodic with deep_tests_v8 and TRICERATOPS always on. The G3 result is
reported as it is.

    NUMBA_NUM_THREADS=1 python scripts/deep_mass.py diplo/results.json data/deep_mass_supplementary.json
"""
import json, sys
import yaml
from transit import data, pipeline, paths

TIC = 190721237
res = json.load(open(sys.argv[1]))
V = res['signals'][0]['vet']
with open(paths.cal_path('deep_tests_v8.yaml')) as fh:
    dcal = yaml.safe_load(fh)
L = data.load(TIC)
st = data.star(TIC)
assert not (st.get("mass") == st.get("mass")), "TIC now has a mass: use deep.py"
st["mass"] = 1.12   # supplementary: log g 4.20 (CHIRON, ExoFOP, mean of 4.22 and 4.19) with the TIC radius 1.39 gives 1.12 solar masses


def show(name, cks):
    for c in cks:
        print(name, c.test, c.outcome, c.value, c.reason[:200] if c.reason else '', flush=True)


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
