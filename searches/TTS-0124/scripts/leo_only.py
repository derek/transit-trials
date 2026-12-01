"""LEO-Vetter alone on an earlier deep-test signal whose LEO step was not measured (the leo_vetter package was missing
before the DIPLO switch). Same call as side.py / pipeline.deep_periodic.  python3 leo_only.py TIC P triage.jsonl"""
import sys, json, dataclasses, numpy as np
import transit
from transit import data, periodic, star as _star, vetters as _vt
from transit.outcome import jsonable
tic, P, tri = int(sys.argv[1]), float(sys.argv[2]), sys.argv[3]
for l in open(tri):
    r = json.loads(l)
    if r.get('tic') == tic and 'vet' in r and abs(r['vet']['P'] / P - 1) < 1e-4 and not r.get('invert') and not r.get('dup_of'):
        V = r['vet']
L = data.load(tic); st = data.star(tic)
t, f, sd, _ = periodic.prep(L, star=st)
c = _vt.leo(tic, t, f, np.full(len(t), sd), V['P'], V['t0'], V['dur_h'] / 24, _star.measure(st), st)
d = dataclasses.asdict(c)
print('CHECK', d['test'], d['outcome'], d['value'], '|', d['reason'], flush=True)
json.dump(jsonable(dict(tic=tic, P=V['P'], toolkit=transit.__version__, checks=[d])), open(f'leo_{tic}.json', 'w'), indent=1, default=str)
