"""TRICERATOPS alone for the two leads (the s07 run hit a broken pytransit install; pixels etc. are in
data/deep_info/<tic>.json). Same call as pipeline.deep_periodic: last 3 sectors, +-3 durations around transit.
   python3 scripts/s08_triceratops.py TIC run_dir [N] -> data/deep_info/<tic>_triceratops[_sN].json
With N, the file also carries top-level FPP and NFPP (the form the website reads); TRICERATOPS draws random
samples, so repeated runs N = 1, 2, 3 give the spread."""
import sys, os, json
sys.path.insert(0, '/home/user/transit-trial/tools'); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, yaml
from transit import data, periodic, vetters
from transit.outcome import jsonable
tic, run = int(sys.argv[1]), sys.argv[2]
if run.endswith('run_qlp'):
    import qlp; qlp.install()
elif run.endswith('run_tesscut'):
    z = np.load(f'{run}/lc_{tic}.npz'); LC = {k: z[k] for k in z.files}
    data.load = lambda t, *a, **k: LC
V = json.load(open(f'data/deep_info/{tic}.json'))['V']
cal = yaml.safe_load(open('/home/user/transit-trial/calibration/deep_tests_v3.yaml'))
L = data.load(tic); st = data.star(tic)
t, f, sd, _ = periodic.prep(L, star=st)
P, t0, dur = V['P'], V['t0'], V['dur_h'] / 24
ph = (((t - t0) / P + 0.5) % 1 - 0.5) * P
m = np.abs(ph) < 3 * dur
secs = sorted(set(int(x) for x in L['s']))[-3:]
c = vetters.triceratops(tic, secs, ph[m], f[m], sd, P, max(V.get('depth', 0) or 0, 1e-6),
                        validate_below=cal['triceratops']['validate_below'])
out = jsonable(c.__dict__)
suffix = f'_s{sys.argv[3]}' if len(sys.argv) > 3 else ''
if suffix:
    out['FPP'] = out.get('value'); out['NFPP'] = (out.get('extra') or {}).get('NFPP')
json.dump(out, open(f'data/deep_info/{tic}_triceratops{suffix}.json', 'w'), indent=1, default=str)
print(c)
