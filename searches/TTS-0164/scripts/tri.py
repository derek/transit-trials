"""TRICERATOPS on Ember's light curve cleaned WITHOUT DIPLO (Gaussian-process cleaning of NASA's PDCSAP flux).

Inputs mirror the toolkit's 27 Nov 2026 run (paper/data/triceratops_20runs_2026-11-27.json) except the light
curve: the same tool and version (triceratops 1.1.0 through DIPLO 0.5.0's vetters.triceratops, deep_tests_v5
settings: one cadence, 20 runs, parallel), the same last three sectors for the apertures, no neighbours removed
by hand. Period, mid-time and depth (k^2) come from this recheck's own GP fit (results.json). The cadence is the
native 200-second data of sectors 61-69 (the most points near transit), with its own out-of-transit scatter.
Usage: python3 tri.py [n_runs]
"""
import json, sys, os, time
import numpy as np
from transit import vetters

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'data')   # outputs go to ../data
N = int(sys.argv[1]) if len(sys.argv) > 1 else 20
R = json.load(open(os.path.join(OUT, 'results.json')))
fit = R['fits']['gp']
P, t0, depth = fit['P'][0], fit['t0'][0], fit['depth_k2'][0]
dur = fit['T14_h'][0] / 24
z = np.load(os.path.join(OUT, 'lc_gp_for_triceratops.npz'))
t, f, s, te = z['t'], z['f'], z['s'], z['texp']
ph = (((t - t0) / P + 0.5) % 1 - 0.5) * P
m = (np.abs(ph) < 3 * dur) & np.isfinite(f)
use = 200
g = m & (np.round(te * 86400) == use)
oot = g & (np.abs(ph) > dur)
err = float(1.4826 * np.median(np.abs(f[oot] - np.median(f[oot]))))
secs = sorted(set(int(x) for x in R['lightcurve']['sectors']))[-3:]
inputs = dict(source='recheck GP fit (depth = k^2), PDCSAP cleaned by a Gaussian process, no DIPLO cleaning', t0=t0,
              exposure_seconds=use, flux_err_source='scatter outside transit, 200 s cadence',
              points_by_exposure_seconds={int(v): int(c) for v, c in zip(*np.unique(np.round(te[m] * 86400).astype(int), return_counts=True))})
tm = time.time()
c = vetters.triceratops(38699429, secs, ph[g], f[g], err, P, depth, validate_below=0.015, nfpp_below=0.001,
                        n_runs=N, parallel=True, exptime=use / 86400, inputs=inputs)
out = dict(what='TRICERATOPS on the GP-cleaned NASA PDCSAP light curve (no DIPLO cleaning)', run_utc_end=time.strftime('%Y-%m-%dT%H:%MZ', time.gmtime()),
           seconds=round(time.time() - tm), outcome=c.outcome, value=c.value, reason=c.reason,
           extra=json.loads(json.dumps(c.extra, default=lambda x: x.tolist() if hasattr(x, 'tolist') else str(x))))
runs = np.array(out['extra'].get('runs', []), float)
if len(runs):
    out['FPP_mean'], out['FPP_sd'] = float(runs[:, 0].mean()), float(runs[:, 0].std(ddof=1))
    out['FPP_range'] = [float(runs[:, 0].min()), float(runs[:, 0].max())]
    out['NFPP_mean'], out['NFPP_sd'] = float(runs[:, 1].mean()), float(runs[:, 1].std(ddof=1))
    out['NFPP_range'] = [float(runs[:, 1].min()), float(runs[:, 1].max())]
json.dump(out, open(os.path.join(OUT, 'triceratops_gp_20runs.json'), 'w'), indent=1)
print(json.dumps({k: out.get(k) for k in ('outcome', 'FPP_mean', 'FPP_range', 'NFPP_mean', 'NFPP_range', 'seconds')}))
