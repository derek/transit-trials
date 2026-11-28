"""Run from the repository root: python3 cases/TTC-0005/predictions/timing_forecast.py > cases/TTC-0005/predictions/timing_forecast.json

Trinity (TIC 167304040): spread of the eclipse-timing forecast (model minus the fitted average schedule) at
mid-2027 and 2030.0, from the best fit's covariance (scaled by reduced chi2) and a bootstrap over timing points."""
import sys, json, os
import numpy as np
D = os.path.abspath("searches/TTS-0029/data/tic167304040"); sys.path.insert(0, os.path.join(D, '..', '..', 'scripts', 'tic167304040'))
os.chdir(D)
from ltte import model, res, data, T0
from scipy.optimize import least_squares
Dd, T, y, e = data(); xb = np.array(json.load(open('ltte_fit.json'))['best'])
s = least_squares(res, xb, args=(T, y, e), max_nfev=5000)
x = s.x; chi2 = 2*s.cost; n = len(T)
cov = np.linalg.inv(s.jac.T@s.jac)*max(1, chi2/(n-7))
def ahead(p, yr):
    t = (yr-2000)*365.25+2451544.5-2457000
    return model(p, np.array([t]))[0]-(p[5]+p[6]*(t-T0))
rng = np.random.default_rng(2)
draws = rng.multivariate_normal(x, cov, 4000)
boot = []
for _ in range(200):
    i = rng.integers(0, n, n)
    try: boot.append(least_squares(res, x, args=(T[i], y[i], e[i]), max_nfev=2000).x)
    except Exception: pass
out = {'made_by': 'cases/TTC-0005/predictions/timing_forecast.py', 'source': 'searches/TTS-0029/data/tic167304040/oc_all.csv', 'best_P2_yr': x[0]/365.25, 'chi2': chi2, 'n': n}
for yr in (2027.5, 2030.0):
    a = np.array([ahead(p, yr) for p in draws]); b = np.array([ahead(p, yr) for p in boot])
    out[str(yr)] = {'best_min': ahead(x, yr), 'cov_2.5_50_97.5': np.percentile(a, [2.5, 50, 97.5]).tolist(),
                    'boot_2.5_50_97.5': np.percentile(b, [2.5, 50, 97.5]).tolist()}
print(json.dumps(out, indent=1, default=float))
