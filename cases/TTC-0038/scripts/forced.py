"""TOI-2265.01 (TIC 310231275): the toolkit's quick and deep tests (and TRICERATOPS) on NASA's signal, at the
ephemeris measured in phase.py, because DIPLO 0.2.0's search did not find the dip (diplo-run/REPORT.md).
Same toolkit functions and frozen cutoffs as `diplo --config rules/tt-full.yaml` (periodic_gates_v7,
deep_tests_v8). Two departures, both written in the report: (1) the starting signal is fixed at NASA's period
(vet.refine is replaced by the fixed numbers, because it otherwise jumps to a stronger alias of noise, see
forced_toolkit_data.json); (2) the 2-minute SPOC light curves are used (the cadence NASA found the dip in);
DIPLO 0.2.0 reads the 10-minute TESS-SPOC ones.
Usage: python forced.py PHASE_JSON OUTDIR [--deep] [--tri]"""
import json, sys, os, time, yaml
import numpy as np
from transit import data, known, pipeline, periodic, vet as _vet
from transit.paths import cal_path
from transit.cli import _cheap_checks
import gates

TIC = 310231275
ph = json.load(open(sys.argv[1]))['near_toi']
out = sys.argv[2]; os.makedirs(out, exist_ok=True)
FIX = (ph['P'], ph['t0'], ph['dur_h'] / 24, ph['depth_ppm'] / 1e6, ph['snr'])
_vet.refine = lambda *a, **k: FIX             # the fixed signal (see the docstring)

def J(o):
    if isinstance(o, dict): return {str(k): J(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)): return [J(v) for v in o]
    if isinstance(o, np.generic): return J(o.item())
    if isinstance(o, np.ndarray): return J(o.tolist())
    if isinstance(o, float) and not np.isfinite(o): return None
    if hasattr(o, '__dict__') and not isinstance(o, type): return J(vars(o))
    return o

cal = gates.load('periodic_gates', 7)
dcal = yaml.safe_load(open(cal_path('deep_tests_v8.yaml')))
L = data.load(TIC, source='spoc2min'); st = data.star(TIC)
kn = known.for_star(TIC); fetched = known.fetched()
prepped = periodic.prep(L, star=st)
V = _vet.measure(L, st, dict(P=FIX[0], dur=FIX[2], sde=None, mode='forced', iter=0), prepped=prepped)
V['depth'] = V['depth_ppm'] / 1e6
g = gates.evaluate(V, st, kn['tce_periods'], kn['known_periods'], cal)
row = dict(vet=V, verdict=g.verdict, outcomes=[list(o) for o in g.outcomes])
cheap = _cheap_checks(row)
res = dict(tic=TIC, fixed_signal=dict(zip(['P', 't0', 'dur_d', 'depth', 'snr'], FIX)), source='spoc2min',
           sectors=sorted(set(int(x) for x in L['s'])), lists_fetched_utc=fetched,
           known=dict(known_periods=kn.get('known_periods'), tce_periods=kn.get('tce_periods')),
           vet=V, quick_verdict=g.verdict, quick=[dict(test=c.test, outcome=c.outcome, value=c.value, cut=c.cut, reason=c.reason) for c in cheap],
           outcomes=row['outcomes'])
print('quick verdict', g.verdict); [print(' ', o) for o in row['outcomes']]
json.dump(J(res), open(os.path.join(out, 'forced_quick.json'), 'w'), indent=1)
if '--deep' in sys.argv:
    clock = time.time()
    deep, det = pipeline.deep_periodic(TIC, V, dcal, run_triceratops=True if '--tri' in sys.argv else False, L=L, st=st,
                                       progress=lambda n, c: print('done', n, [(x.test, x.outcome, x.value) for x in c], flush=True))
    res['deep'] = [dict(test=c.test, outcome=c.outcome, value=c.value, cut=c.cut, reason=c.reason, extra=c.extra) for c in deep]
    res['deep_details'] = det
    res['deep_seconds'] = round(time.time() - clock)
    json.dump(J(res), open(os.path.join(out, 'forced_full.json'), 'w'), indent=1, default=str)
print('written', flush=True)
