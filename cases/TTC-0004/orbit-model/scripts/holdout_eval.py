"""Hold-out test: the fit made from scratch without the 2025 eclipses (epochs >= 128), polished,
then used to forecast the 2025 main and second eclipse times, compared with what TESS saw."""
import os
import sys, json, glob, numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fit2 import load_data, make_resid, lsq, W
from dyn import predict
R = []
for f in glob.glob(W + 'ho_*.json'): R += json.load(open(f))
R.sort(key=lambda r: r['chi2'])
D = load_data(128); r = make_resid(D, dt=0.05)
q = lsq(r, np.array(R[0]['p']), nfev=300); p = q.x
P = pd.read_csv(W + 'fit_data.csv'); S = pd.read_csv(W + 'fit_data_sec.csv')
P = P[P.k >= 128]; S = S[S.k >= 128]
tp, _ = predict(p, P.k.values - 74, dt=0.05); ts, _ = predict(p, S.k.values - 74, dt=0.05, kind=np.array(['s'] * len(S)))
dp = (P['T'].values - tp) * 1440; ds = (S['T'].values - ts) * 1440
# what a 'no change' forecast would give: the 2023 offset carried forward on the 2023 local period
pre = pd.read_csv(W + 'fit_data.csv'); pre = pre[(pre.k >= 95) & (pre.k < 128)]
c = np.polyfit(pre.k, pre['T'], 1); naive = (P['T'].values - np.polyval(c, P.k.values)) * 1440
out = dict(train_chi2=float(2 * q.cost), n_train=int(len(D['T']) + D['np_']), params=p.tolist(),
           main=dict(k=P.k.tolist(), resid_min=dp.round(2).tolist(), err_min=(P.eT_use.values * 1440).round(2).tolist(),
                     rms_min=float(np.sqrt(np.mean(dp ** 2))), max_abs_min=float(np.max(np.abs(dp))),
                     chi2=float(np.sum((dp / (P.eT_use.values * 1440)) ** 2)), n=int(len(dp))),
           second=dict(k=S.k.tolist(), resid_min=ds.round(1).tolist(), err_min=(S.eT_use.values * 1440).round(1).tolist(),
                       chi2=float(np.sum((ds / (S.eT_use.values * 1440)) ** 2)), n=int(len(ds))),
           straight_line_from_2023=dict(rms_min=float(np.sqrt(np.mean(naive ** 2))), max_abs_min=float(np.max(np.abs(naive)))),
           swing_2025_ptp_min=float(np.ptp((P['T'].values - np.polyval(np.polyfit(P.k, P['T'], 1), P.k)) * 1440)))
json.dump(out, open(W + 'holdout.json', 'w'), indent=1)
print(json.dumps({k: v for k, v in out.items() if k != 'params'}, indent=1))
# forecast spread: 300 draws from the hold-out fit's covariance (Laplace approximation, errors scaled to chi2r=1 if above)
J = q.jac; dof = max(len(q.fun) - len(p), 1); s2 = max(2 * q.cost / dof, 1.0)
cov = np.linalg.pinv(J.T @ J) * s2; rng = np.random.default_rng(5)
draws = rng.multivariate_normal(p, cov, 300); F = []
for d in draws:
    t, _ = predict(d, P.k.values - 74, dt=0.1)
    if t is not None: F.append(t)
F = np.array(F); lo, hi = np.percentile(F, [2.5, 97.5], 0)
out['main']['forecast_95_halfwidth_min'] = ((hi - lo) / 2 * 1440).round(1).tolist()
out['main']['inside_95'] = int(np.sum((P['T'].values >= lo) & (P['T'].values <= hi)))
out['main']['n_draws_valid'] = int(len(F))
json.dump(out, open(W + 'holdout.json', 'w'), indent=1)
print('forecast 95% half-width (min):', out['main']['forecast_95_halfwidth_min'], 'inside:', out['main']['inside_95'], '/', len(P))
