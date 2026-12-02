"""Snapshot dip test on Gaia DR4 epoch photometry.
usage: snap.py EPOCH_CSV P_DAYS T0_BTJD T14_H SIGMA_T_H [--phase-offset-d X]
A snapshot counts as in-dip only if it is inside the dip for every timing within +-3 sigma (frozen N6 convention).
Rule (frozen N6): pass if in-dip mean >= 2/3 of the depth at > 3 sigma; fail if depth + 3 sigma < 1/3 depth;
else unmeasured. Depth reference given by caller (--depth)."""
import sys, json, numpy as np, pandas as pd, argparse
a = argparse.ArgumentParser()
a.add_argument('csv'); a.add_argument('P', type=float); a.add_argument('T0', type=float)
a.add_argument('T14', type=float); a.add_argument('sig', type=float)
a.add_argument('--depth', type=float, required=True); a.add_argument('--band', default='g')
a.add_argument('--outer', type=float, default=None, help='out-of-dip if |dt| > this many hours (default T14/2+3sig)')
o = a.parse_args()
d = pd.read_csv(o.csv)
t = d[f'{o.band}_obs_time'].values; f = d[f'{o.band}_flux'].values
ok = np.isfinite(t) & np.isfinite(f) & (f > 0)
# only rows not rejected: VALID_DATA=false returns all; drop flagged rejected if column present
if 'rejected_by_photometry' in d: ok &= ~d['rejected_by_photometry'].astype(bool)
t, f = t[ok], f[ok]
bjd = t + 2455197.5 - 18.6/86400            # TCB days since J2010 -> approx BJD_TDB
btjd = bjd - 2457000
ph = ((btjd - o.T0) / o.P + 0.5) % 1 - 0.5
dt_h = ph * o.P * 24
half = o.T14 / 2
inn = np.abs(dt_h) + 3*o.sig < half
outer = o.outer if o.outer else half + 3*o.sig
out = np.abs(dt_h) > outer
ref = np.median(f[out]); rel = 1 - f/ref
mad = 1.4826*np.median(np.abs(rel[out] - np.median(rel[out])))
r = dict(n=int(len(f)), n_out=int(out.sum()), n_in=int(inn.sum()), out_scatter=mad,
         in_dt_h=[round(x,3) for x in dt_h[inn]], in_depths=[round(x,5) for x in rel[inn]],
         unsure_dt_h=[round(x,3) for x in dt_h[~inn & ~out]], unsure_depths=[round(x,5) for x in rel[~inn & ~out]],
         depth_ref=o.depth)
if inn.sum():
    m = rel[inn].mean(); e = mad/np.sqrt(inn.sum()); r.update(depth_meas=m, depth_err=e, snr=m/e)
    # how many out-of-dip snapshots are at least as faint (tail check)
    r['out_as_faint'] = int((rel[out] >= m).sum())
    if m >= 2/3*o.depth and m/e > 3: r['N6'] = 'pass'
    elif m + 3*e < o.depth/3: r['N6'] = 'fail'
    else: r['N6'] = 'unmeasured'
else:
    r['N6'] = 'unmeasured'; r['why'] = 'no snapshot surely inside a dip'
print(json.dumps(r, indent=1))
