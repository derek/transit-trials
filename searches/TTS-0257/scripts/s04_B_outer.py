"""TTS-0257 s04: star B (Gaia ...123328), outer orbit. Profile of chi2 against period (e and phase free at each period), plus the
jerk (acceleration + jerk, no orbit) alternative. Usage: python3 s04_B_outer.py"""
import sys, json, numpy as np
sys.path.insert(0, __file__.rsplit('/', 1)[0]); import mo
from multiprocessing import Pool
MODE = sys.argv[1] if len(sys.argv) > 1 else 'ccd'     # ccd | drop3 | jitter
d = dict(np.load('data/passes_B.npz'))
if MODE == 'drop3':        # drop the 3 passes the CCD-error best fit misses by >2 mas (all within 2015.0-2015.3): post-hoc, so only a robustness check
    P0 = 1725.86; tr = float(np.mean(d['t'])); chi, e, tp, b = mo.fit_fixedP(d, P0, tr); r = d['w'] - mo.design(d, [(P0, e, tp)], tr) @ b
    keep = np.abs(r) < 2.0; print('dropping', int((~keep).sum()), 'passes at', (d['t'][~keep] / 365.25 + 2010).round(3)); d = {k: v[keep] for k, v in d.items()}
if MODE == 'jitter':       # add 0.8 mas (the CCD-error fit's residual scatter, outliers included) in quadrature to every pass
    d['sig'] = np.sqrt(d['sig'] ** 2 + 0.8 ** 2)
t_ref = float(np.mean(d['t'])); n = len(d['t'])
chi_single, _ = mo.lin(d, [], t_ref)
t = d['t'] - t_ref; s, c = np.sin(d['psi']), np.cos(d['psi'])
acc = np.vstack([s*t*t/2, c*t*t/2]).T; jerk = np.vstack([s*t**3/6, c*t**3/6]).T
chi_acc = mo.lin(d, [], t_ref, extra=acc)[0]; chi_jerk = mo.lin(d, [], t_ref, extra=np.hstack([acc, jerk]))[0]
grid = np.exp(np.linspace(np.log(150), np.log(9000), 120))
def one(P):
    chi, e, tp, beta = mo.fit_fixedP(d, P, t_ref); return float(P), chi, e, beta[5:9].tolist()
if __name__ == '__main__':
    with Pool(4) as p: prof = p.map(one, [float(x) for x in grid])
    best = min(prof, key=lambda r: r[1]); dof = n - 12
    scale = best[1] / dof                      # rescale errors so the best fit has chi2/dof = 1
    out = dict(n=n, chi_single=chi_single, chi_accel=chi_acc, chi_accel_jerk=chi_jerk, best=dict(P=best[0], chi2=best[1], e=best[2], elements=mo.elements(*best[3]), dof=dof, chi2_per_dof=scale),
               profile=[dict(P=r[0], chi2=r[1], e=r[2], a0=mo.elements(*r[3])[0]) for r in prof])
    # interval: delta chi2 (rescaled) < 1 / 4 / 9
    ok = lambda lim: [r[0] for r in prof if (r[1] - best[1]) / max(scale, 1) < lim]
    out['P_1sigma'] = [min(ok(1)), max(ok(1))]; out['P_2sigma'] = [min(ok(4)), max(ok(4))]; out['P_3sigma'] = [min(ok(9)), max(ok(9))]
    for P0 in (1176.07, 1386.9, 2058.8):
        r = min(prof, key=lambda q: abs(q[0] - P0)); out[f'chi2_at_{P0}'] = dict(nearest_grid_P=r[0], chi2=r[1], delta_rescaled=(r[1]-best[1])/max(scale, 1))
    json.dump(out, open(f'data/B_outer_{MODE}.json', 'w'), indent=1)
    print(json.dumps({k: v for k, v in out.items() if k != 'profile'}, indent=1))
