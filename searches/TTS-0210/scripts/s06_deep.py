"""DIPLO deep_periodic (frozen deep_tests_v10, DIPLO 0.8.0's current file: star density, fit shape, pixels, aperture,
LEO-Vetter, hold-out, Gaia flags, NASA full-frame reports, then TRICERATOPS) on Oasis's 1.786-day signal, using the
neighbours-removed light curve of s05 and the giant_gates_v2 vet record. Each step is appended to
data/deep_neighbours_removed.jsonl as it finishes.

    python scripts/s06_deep.py            # every test except TRICERATOPS (this machine; TRICERATOPS needs ~14 GB)
    python scripts/s06_deep.py --tri      # the same plus TRICERATOPS (GitHub Actions, workflow oasis-triceratops)"""
import json, sys, yaml
sys.path.insert(0, 'scripts')
import tic_vizier; tic_vizier.patch()
from transit import pipeline, paths
from transit.outcome import jsonable
import numpy as np
from transit import data

TIC = 331695337
tri = '--tri' in sys.argv
cal = yaml.safe_load(open(paths.cal_path('deep_tests_v10.yaml')))
z = np.load('data/oasis_neighbours_removed.npz')
f = z['flux']


class B(dict):
    meta = {}


err = np.full(len(f), np.nanstd(np.diff(f[np.isfinite(f)])) / np.sqrt(2))
L = data.from_bundle(B(time=z['time'], sector=z['sector'], pdcsap_flux=f, pdcsap_flux_err=err, quality=z['quality'],
                       sap_bkg=z['bkg'], mom_centr1=z['cx'], mom_centr2=z['cy']))
rows = json.load(open('data/gates_neighbours_removed.json'))['runs']['giant_gates_v2_real']
V = rows[0]['vet']
name = 'data/deep_neighbours_removed%s.jsonl' % ('_triceratops' if tri else '')
out = open(name, 'w')


def prog(step, checks):
    out.write(json.dumps(jsonable(dict(step=step, checks=[c.__dict__ for c in checks])), default=str) + '\n'); out.flush()
    for c in checks:
        print(step, c.test, c.outcome, str(c.value)[:50], '|', str(c.reason)[:220], flush=True)


checks, det = pipeline.deep_periodic(TIC, V, cal, run_triceratops='survivors' if tri else False, L=L, progress=prog)
out.write(json.dumps(jsonable(dict(step='done', verdict=pipeline.overall(checks, cal),
                                   skipped=det.get('triceratops_skipped'))), default=str) + '\n')
print('DONE', pipeline.overall(checks, cal), det.get('triceratops_skipped'))
