"""Dry run of deep_tests_v7 on TIC 445886244 (TTC-0024): same inputs as its 28 Nov v5 score
(TESScut photometry from searches/TTS-0041/scripts/s05_tesscut.py, final fit, one cadence), with the
pixel-excluded neighbours left out. N judged runs; the v5 20-run score (every neighbour in) is the comparison."""
import sys, os, json, time
R = '/home/user/transit-trials'
sys.path.insert(0, R + '/tools'); sys.path.insert(1, R + '/searches/TTS-0041/scripts')
os.chdir('/tmp/claude-0/dry')
import numpy as np, pandas as pd, yaml
from transit import data, periodic, pipeline, fit as _fit, vetters
from transit.outcome import PASS, jsonable
os.chdir(R + '/searches/TTS-0041'); import s05_tesscut; os.chdir('/tmp/claude-0/dry')
tic = 445886244; N = int(sys.argv[1]) if len(sys.argv) > 1 else 10
cal = yaml.safe_load(open(R + '/calibration/deep_tests_v7.yaml'))
D = json.load(open(R + '/searches/TTS-0041/data/deep_info/445886244.json'))
V = D['V']; pix = D['details']['pixels']
host = {c['test']: c['outcome'] for c in D['checks']}['pixel.host']
cone = pd.DataFrame(data.lc.gaia_cone(tic, radius_arcsec=60)); cone['source_id'] = cone['source_id'].astype('int64')
for g in pix['inside_limit']:      # the 26 Nov record predates the position fields; add them from the same Gaia cone
    r = cone[cone.source_id == g['source_id']].iloc[0]
    g.update(ra=float(r.ra), dec=float(r.dec), pmra=float(r.pmra), pmdec=float(r.pmdec))
L = s05_tesscut.photometry(tic); st = data.star(tic)
t, f, sd, _ = periodic.prep(L, star=st)
s = pipeline._sectors_for(L, t)
fr = _fit.fit_periodic(t, f, s, sd, V['P'], V['t0'], V['dur_h'] / 24)
ph, fl, err, P, depth, kw = pipeline._triceratops_inputs(t, f, s, sd, V, fr, max(V.get('depth', 0) or 0, 1e-6))
print('inputs', kw['inputs'], 'depth', depth, 'P', P, flush=True)
secs = sorted(set(int(x) for x in L['s']))[-3:]
ct = cal['triceratops']
px = dict(ct['drop_pixel_excluded'], raw_runs=0, host=host, pixels=pix)
t0 = time.time()
c = vetters.triceratops(tic, secs, ph, fl, err, P, depth, validate_below=ct['validate_below'], nfpp_below=ct['nfpp_below'],
                        n_runs=N, parallel=True, pixel_exclusion=px, **kw)
out = jsonable(c.__dict__); out.update(tic=tic, seconds=round(time.time() - t0, 1), run_utc=time.strftime('%Y-%m-%dT%H:%MZ', time.gmtime()),
                                    settings='calibration/deep_tests_v7.yaml triceratops block (raw_runs 0 in this dry run)',
                                    compare='searches/TTS-0041/data/deep_info/445886244_triceratops_20runs_2026-11-28.json')
json.dump(out, open('/tmp/claude-0/dry/445886244_v7.json', 'w'), indent=1, default=str)
print(c.outcome, c.value, c.reason, flush=True)
