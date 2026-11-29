"""Polish the best from-scratch fit of planted orbit C (inject_ms.py) with more steps, same fake data."""
import os
import sys, json, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import runpy
sys.argv = ['inject_ms.py', 'C', '0', '0', os.environ.get('JIT_WORK', 'work') + '/out/_tmp.json']
g = runpy.run_path(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'inject_ms.py'))
R = json.load(open(os.environ.get('JIT_WORK', 'work') + '/out/inj_C.json')); R.sort(key=lambda r: r['chi2'])
q = g['lsq'](g['make_resid'](g['F'], dt=0.05), np.array(R[0]['p']), 800)
out = dict(plant='C', chi2=float(2 * q.cost), P2=q.x[6], e2=q.x[8] ** 2 + q.x[9] ** 2, m3=q.x[5], P2_true=1300, e2_true=0.2, m3_true=1.0)
json.dump(out, open(os.environ.get('JIT_WORK', 'work') + '/out/inj_C_polished.json', 'w'), indent=1); print(out)
