"""Deep-test steps that do not need the slow shape fit (pixels, aperture, LEO-Vetter, hold-out, Gaia flags, NASA
full-frame report), run first so the time box is not lost. Ported from searches/TTS-0096/scripts/side.py to the
installed DIPLO package (pinned in requirements.lock); same toolkit calls, current frozen cutoffs deep_tests_v8.
  python3 side.py TIC P   (run/triage.jsonl in the working folder) -> side_TIC.json"""
import sys, json, yaml, dataclasses, numpy as np
import transit
import gates as _g; _g.load("periodic_gates", 8)   # v8 cleaning switch, as in the search (TTS-0139)
from transit import pipeline, data, periodic, known as _known, paths
from transit import star as _star, pixels as _pix, vetters as _vt, aperture as _ap, holdout as _ho
from transit.outcome import jsonable
tic, P = int(sys.argv[1]), float(sys.argv[2])
for l in open('run/triage.jsonl'):
    r = json.loads(l)
    if r.get('tic') == tic and 'vet' in r and abs(r['vet']['P'] / P - 1) < 1e-4 and not r.get('invert') and not r.get('dup_of'):
        V = r['vet']
cal = yaml.safe_load(open(paths.cal_path('deep_tests_v8.yaml')))
print('toolkit', transit.__version__, flush=True)
L = data.load(tic); st = data.star(tic)
t, f, sd, _ = periodic.prep(L, star=st)
P, t0, dur = V['P'], V['t0'], V['dur_h'] / 24
sm = _star.measure(st); depth = max(V.get('depth', 0) or 0, 1e-6)
out = []
def show(cs):
    for c in cs:
        d = dataclasses.asdict(c); out.append(d)
        print('CHECK', d['test'], d['outcome'], str(d['value'])[:40], '|', d['cut'], '|', str(d['reason'])[:250], flush=True)
hc, hd = _ho.run(t, f, sd, V, cal['holdout']); show([pipeline.record_only(hc, cal)])
show([pipeline.rule_out(c, cal, pipeline._mass(sm, st)) for c in pipeline._gaia_flags(st, P, depth)])
show([_known.ffi_check(tic, P, match=cal['ffi_tce'])])
show([_vt.leo(tic, t, f, np.full(len(t), sd), P, t0, dur, sm, st)])
host, cen, pd_ = _pix.run(tic, dict(kind='periodic', P=P, t0=t0, dur=dur), depth, st, cal); show([host, cen])
ap, nbr, apd = _ap.run(tic, dict(kind='periodic', P=P, t0=t0, dur=dur), depth, st, cal); show([pipeline.record_only(ap, cal), nbr])
json.dump(jsonable(dict(tic=tic, toolkit=transit.__version__, checks=out, pixels=pd_, aperture=apd, holdout=hd, star=sm)),
          open(f'side_{tic}.json', 'w'), indent=1, default=str)
print('SIDE DONE')
