"""NASA lists for TIC 271924412: TOI, CTOI, SPOC TCEs (transit.known.for_star) and the TESS-SPOC full-frame
detection reports (known.ffi_check), at period ratios n/m up to 10 against the 4.151-day eclipse period.
    -> data/known.json"""
import os, json
from dataclasses import asdict
from transit import known
from transit.outcome import jsonable
C = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
P = json.load(open(os.path.join(C, 'data/timing.json')))['P_true']
r = known.for_star(271924412)
ratios = {str(p): min(((n, m) for n in range(1, 11) for m in range(1, 11)), key=lambda q: abs(p / P - q[0] / q[1])) for p in r.get('tce_periods') or []}
ff = known.ffi_check(271924412, P=P)
out = dict(P=P, lists=r, tce_period_ratio_n_m=ratios, ffi=jsonable(asdict(ff)))
json.dump(out, open(os.path.join(C, 'data/known.json'), 'w'), indent=1, default=str)
print(json.dumps(out, indent=1, default=str)[:3000])
