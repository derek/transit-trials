"""Hold-out forecast for TIC 271924412 (PROCESS_GUIDE step 8, test etv.holdout_forecast). The pass rule is in
data/holdout_rule.json, written before this script was run. The Gaia-fixed timing model (s3_dynamical_fit.design)
is fitted from scratch on the first 70% of eclipse times (time order) and forecasts the rest.
    -> data/holdout.json"""
import os, sys, json, numpy as np
C = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
import importlib.util, io, contextlib
spec = importlib.util.spec_from_file_location('s3', os.path.join(C, 'scripts/s3_dynamical_fit.py'))
s3 = importlib.util.module_from_spec(spec)
with contextlib.redirect_stdout(io.StringIO()):
    spec.loader.exec_module(s3)          # reuses its data loading and design matrix (refit below from scratch)
T, sT = s3.T, s3.sT
X = s3.design(s3.pr['tp'])
o = np.argsort(T); n_fit = int(round(0.7 * len(T)))
fit_i, hold_i = o[:n_fit], o[n_fit:]
w = 1 / sT


def solve(Xa, ya, wa):
    c, *_ = np.linalg.lstsq(Xa * wa[:, None], ya * wa, rcond=None)
    r = ya - Xa @ c; dof = len(ya) - Xa.shape[1]
    sc = np.sqrt(max(np.sum((r * wa) ** 2) / dof, 1))
    cov = np.linalg.pinv((Xa * wa[:, None]).T @ (Xa * wa[:, None])) * sc ** 2
    return c, r, cov


# the light-delay column is degenerate with nothing when all six columns stay; drop columns with no support in the fit set
c, r_fit, cov = solve(X[fit_i], T[fit_i], w[fit_i])
pred = X[hold_i] @ c; r_hold = T[hold_i] - pred
sd_pred = np.sqrt(np.einsum('ij,jk,ik->i', X[hold_i], cov, X[hold_i]) + np.std(r_fit) ** 2)
X0 = X[:, :3]
c0, r0_fit, _ = solve(X0[fit_i], T[fit_i], w[fit_i])
r0_hold = T[hold_i] - X0[hold_i] @ c0
rms = lambda x: float(np.sqrt(np.mean(x ** 2)) * 1440)
rule = json.load(open(os.path.join(C, 'data/holdout_rule.json')))
res = dict(n_fit=int(n_fit), n_hold=int(len(hold_i)), fit_until_btjd=float(T[fit_i].max()), hold_from_btjd=float(T[hold_i].min()),
           rms_fit_min=rms(r_fit), rms_hold_min=rms(r_hold), rms_line_hold_min=rms(r0_hold), rms_line_fit_min=rms(r0_fit),
           frac_inside_95=float(np.mean(np.abs(r_hold) < 1.96 * sd_pred)), rule=rule['pass_rule'], rule_written_utc=rule['written_utc'])
if res['n_hold'] < 10:
    res['outcome'] = 'unmeasured'
elif res['rms_hold_min'] > res['rms_line_hold_min']:
    res['outcome'] = 'fail'
elif res['rms_hold_min'] <= 3 * res['rms_fit_min'] and res['rms_hold_min'] <= res['rms_line_hold_min'] / 3:
    res['outcome'] = 'pass'
else:
    res['outcome'] = 'caveat'
res['held_out'] = [dict(T=float(T[i]), resid_min=float(rr * 1440), sd_min=float(s * 1440)) for i, rr, s in zip(hold_i, r_hold, sd_pred)]
json.dump(res, open(os.path.join(C, 'data/holdout.json'), 'w'), indent=1)
print({k: v for k, v in res.items() if k != 'held_out'})
