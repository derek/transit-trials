"""Fit a fixed-period sine to Gaia DR4 BP and RP (and G) epoch fluxes; report semi-amplitudes (relative) and errors.
usage: sine.py EPOCH_CSV PERIOD"""
import sys, json, numpy as np, pandas as pd
d = pd.read_csv(sys.argv[1]); P = float(sys.argv[2]); out = {'period': P}
for b in ('g', 'bp', 'rp'):
    t = d[f'{b}_obs_time'].values; f = d[f'{b}_flux'].values; e = d[f'{b}_flux_error'].values
    ok = np.isfinite(t) & np.isfinite(f) & (f > 0)
    t, f, e = t[ok], f[ok], e[ok]; rel = f/np.median(f) - 1
    X = np.c_[np.ones_like(t), np.sin(2*np.pi*t/P), np.cos(2*np.pi*t/P)]
    c, *_ = np.linalg.lstsq(X, rel, rcond=None); res = rel - X @ c
    s = 1.4826*np.median(np.abs(res - np.median(res)))
    cov = np.linalg.inv(X.T @ X) * s**2
    A = np.hypot(c[1], c[2]); eA = np.sqrt((c[1]**2*cov[1,1] + c[2]**2*cov[2,2] + 2*c[1]*c[2]*cov[1,2]))/A
    # false-alarm check: amplitude at 200 nearby wrong periods
    rng = np.random.default_rng(1); null = []
    for Pn in P*rng.uniform(0.8, 1.25, 200):
        Xn = np.c_[np.ones_like(t), np.sin(2*np.pi*t/Pn), np.cos(2*np.pi*t/Pn)]
        cn, *_ = np.linalg.lstsq(Xn, rel, rcond=None); null.append(np.hypot(cn[1], cn[2]))
    out[b] = dict(n=int(len(t)), amp=A, amp_err=eA, snr=A/eA, resid_scatter=s,
                  null_amp_95=float(np.percentile(null, 95)), detected=bool(A/eA > 3 and A > np.percentile(null, 95)))
if out['bp']['detected'] or out['rp']['detected']:
    r = out['rp']['amp']/out['bp']['amp']
    er = r*np.hypot(out['rp']['amp_err']/out['rp']['amp'], out['bp']['amp_err']/out['bp']['amp'])
    out['rp_over_bp'] = r; out['rp_over_bp_err'] = er
print(json.dumps(out, indent=1))
