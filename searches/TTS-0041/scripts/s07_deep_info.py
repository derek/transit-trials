"""Information-only deep tests (pipeline.deep_periodic, deep_tests_v3) for the two signals that failed
ONLY the size gate G3 (Rp < 8 Re): the cheap gates are built for small planets, so a giant-planet-sized
dip can never pass them. This does not change their verdict (the gates are frozen); it shows whether the
pixels, star density, shape, LEO-Vetter and TRICERATOPS see anything that rules them out as well.
   python3 scripts/s07_deep_info.py TIC run_dir  -> data/deep_info/<tic>.json"""
import sys, os, json
sys.path.insert(0, '/home/user/transit-trial/tools'); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, yaml
from transit import pipeline, data
from transit.outcome import jsonable
tic, run = int(sys.argv[1]), sys.argv[2]
if run.endswith('run_qlp'):
    import qlp; qlp.install()
elif run.endswith('run_tesscut'):
    z = np.load(f'{run}/lc_{tic}.npz'); LC = {k: z[k] for k in z.files}
    data.load = lambda t, *a, **k: LC
rows = [json.loads(l) for l in open(f'{run}/triage.jsonl')]
rows = [r for r in rows if r.get('tic') == tic and 'vet' in r and [o[0] for o in r['outcomes'] if o[1] == 'fail'] == ['G3_size']]
V = max(rows, key=lambda r: r['vet']['snr'])['vet']
cal = yaml.safe_load(open('/home/user/transit-trial/calibration/deep_tests_v3.yaml'))
L = data.load(tic); st = data.star(tic)
checks, det = pipeline.deep_periodic(tic, V, cal, L=L, st=st)
os.makedirs('data/deep_info', exist_ok=True)
out = dict(tic=tic, V=V, checks=[c.__dict__ if hasattr(c, '__dict__') else c for c in checks], details=det,
           overall=pipeline.overall(checks, cal))
json.dump(jsonable(out), open(f'data/deep_info/{tic}.json', 'w'), indent=1, default=str)
for c in checks:
    print(c)
print('overall', out['overall'])
