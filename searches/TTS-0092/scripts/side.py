"""Same deep_periodic steps after the fit (pixels, aperture, LEO, holdout, Gaia flags, FFI report), run beside the
slow fit so the time box is not lost. Same toolkit calls and calibration (deep_tests_v7); no result changed."""
import sys, os, json, yaml, dataclasses, numpy as np
sys.path.insert(0, os.environ['TT_TOOLS'])
from transit import pipeline, data, periodic, known as _known
from transit import star as _star, pixels as _pix, vetters as _vt, aperture as _ap, holdout as _ho
from transit.outcome import jsonable
tic, P = int(sys.argv[1]), float(sys.argv[2])
for l in open('run/triage.jsonl'):
    r = json.loads(l)
    if r.get('tic') == tic and 'vet' in r and abs(r['vet']['P'] / P - 1) < 1e-4 and r.get('verdict') == 'PASS':
        V = r['vet']
cal = yaml.safe_load(open(os.path.join(os.environ['TT_TOOLS'], '..', 'calibration', 'deep_tests_v7.yaml')))
L = data.load(tic); st = data.star(tic)
t, f, sd, _ = periodic.prep(L, star=st)
P, t0, dur = V['P'], V['t0'], V['dur_h'] / 24
sm = _star.measure(st); depth = max(V.get('depth', 0) or 0, 1e-6)
out = []
def show(cs):
    for c in cs:
        d = dataclasses.asdict(c); out.append(d)
        print('CHECK', d['test'], d['outcome'], str(d['value'])[:40], '|', d['cut'], '|', str(d['reason'])[:250], flush=True)
host, cen, pd_ = _pix.run(tic, dict(kind='periodic', P=P, t0=t0, dur=dur), depth, st, cal); show([host, cen])
ap, nbr, apd = _ap.run(tic, dict(kind='periodic', P=P, t0=t0, dur=dur), depth, st, cal); show([pipeline.record_only(ap, cal), nbr])
show([_vt.leo(tic, t, f, np.full(len(t), sd), P, t0, dur, sm, st)])
hc, hd = _ho.run(t, f, sd, V, cal['holdout']); show([pipeline.record_only(hc, cal)])
show([pipeline.rule_out(c, cal, pipeline._mass(sm, st)) for c in pipeline._gaia_flags(st, P, depth)])
show([_known.ffi_check(tic, P, match=cal['ffi_tce'])])
json.dump(jsonable(dict(tic=tic, checks=out, pixels=pd_, aperture=apd, holdout=hd, star=sm)), open(f'side_{tic}.json', 'w'), indent=1, default=str)
print('SIDE DONE')
