"""Shared set-up for the third-star timing models of Waltz (TTC-0026, TIC 237290473) and Beacon (TTC-0028,
TIC 233193944, HD 160861). Both cases use these scripts; each writes into its own cases/TTC-NNNN/orbit-model/.

Bulk light curves come from the shared cache (lccache) and are not stored; T3_WORK names a scratch folder."""
import os, sys, json
import numpy as np
sys.path.insert(0, '/mnt/project-files/shared-data')
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..'))
WORK = os.environ.get('T3_WORK', '/tmp/t3work')
os.makedirs(WORK, exist_ok=True)

STARS = {
    'waltz': dict(case='TTC-0026', tic=237290473, gaia=2287990208850736512, P=0.8324161, name='Waltz'),
    'beacon': dict(case='TTC-0028', tic=233193944, gaia=1637692474737869440, P=2.5055407, name='Beacon'),
}


def star(key):
    s = dict(STARS[key]); s['key'] = key
    s['out'] = os.path.join(ROOT, 'cases', s['case'], 'orbit-model')
    s['data'] = os.path.join(s['out'], 'data'); s['figs'] = os.path.join(s['out'], 'figures')
    os.makedirs(s['data'], exist_ok=True); os.makedirs(s['figs'], exist_ok=True)
    return s


def dump(obj, path):
    json.dump(obj, open(path, 'w'), indent=1, default=lambda v: float(v) if isinstance(v, np.floating) else
              int(v) if isinstance(v, np.integer) else v.tolist() if isinstance(v, np.ndarray) else str(v))
