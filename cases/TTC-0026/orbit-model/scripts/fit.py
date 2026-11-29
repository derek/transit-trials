"""Step 4: fit the timing model, from scratch, over a grid of outer periods (no start values from earlier
fits), then sample it (emcee). Also the competing explanations: a straight schedule, and a steadily changing
period (parabola), each with the same free error term.

Usage: fit.py waltz|beacon [--before BTJD] [--tag NAME]
--before keeps only eclipses before that date (the hold-out test uses it; nothing from later data is used)."""
from common import *
import argparse, pandas as pd, emcee
from scipy.optimize import least_squares
import ltte as L

ap = argparse.ArgumentParser(); ap.add_argument('key'); ap.add_argument('--before', type=float); ap.add_argument('--tag', default='full')
ap.add_argument('--steps', type=int, default=6000); ap.add_argument('--P2max', type=float, default=20000)
a = ap.parse_args()
s = star(a.key)
D = pd.read_csv(os.path.join(s['data'], 'eclipse_times.csv'))
if a.before: D = D[D['T'] < a.before]
n = D['cycle'].values; sec = (D['kind'] == 'second').values.astype(float); T = D['T'].values; err = D['err'].values * L.DAY
span = T.max() - T.min()
# straight schedule
X = np.c_[np.ones_like(n), n, sec]; c_lin, *_ = np.linalg.lstsq(X / err[:, None], T / err, rcond=None)


def fit_from(p0, lo, hi):
    def r(p):
        q = np.r_[p, 0.0]
        if q[6] ** 2 + q[7] ** 2 >= 0.95: return np.full(len(T), 1e3 * (1 + q[6] ** 2 + q[7] ** 2))   # outside e < 0.95
        return L.resid_min(q, n, sec, T) / err
    return least_squares(r, p0, bounds=(lo, hi), x_scale='jac', max_nfev=4000)


lo = [-np.inf, 0, -np.inf, 50, -np.inf, 0, -0.97, -0.97]; hi = [np.inf, np.inf, np.inf, a.P2max, np.inf, 200, 0.97, 0.97]
grid = np.exp(np.linspace(np.log(max(100, span / 10)), np.log(min(a.P2max * 0.99, 6 * span)), 40))
scan, best = [], None
A0 = np.ptp((T - X @ c_lin) * L.DAY) / 2
for P2 in grid:
    bb = None
    for e0 in (0.1, 0.4, 0.7):
        for w0 in np.linspace(-np.pi, np.pi, 4, endpoint=False):
            for f0 in (0.0, 0.33, 0.67):
                p0 = [c_lin[0], c_lin[1], c_lin[2], P2, T.min() + f0 * P2, max(A0, 0.1), np.sqrt(e0) * np.cos(w0), np.sqrt(e0) * np.sin(w0)]
                l2 = list(lo); h2 = list(hi); l2[3] = P2 * 0.999; h2[3] = P2 * 1.001
                try: r = fit_from(p0, l2, h2)
                except Exception: continue
                if bb is None or r.cost < bb.cost: bb = r
    scan.append((P2, 2 * bb.cost)); 
    if best is None or bb.cost < best.cost: best = bb
r = fit_from(best.x, lo, hi)
chi2 = 2 * r.cost; dof = len(T) - 8
# competing explanations
X2 = np.c_[np.ones_like(n), n, n * n, sec]
W = 1 / err[:, None]
c1 = np.linalg.lstsq(X * W, T * W[:, 0], rcond=None)[0]
chi2_lin = float(np.sum((((T - X @ c1) * L.DAY) / err) ** 2))
cq = np.linalg.lstsq(X2 * W, T * W[:, 0], rcond=None)[0]
chi2_quad = float(np.sum((((T - X2 @ cq) * L.DAY) / err) ** 2))

# sampling, with a free extra error term (lnjit, minutes)
p_best = np.r_[r.x, np.log(max(np.sqrt(max(chi2 / dof - 1, 0)) * np.median(err), 0.01))]
ndim, nw = 9, 40
rng = np.random.default_rng(1)
def lnp(p):
    lp = L.lnprior(p, a.P2max)
    return lp + L.lnlike(p, n, sec, T, err) if np.isfinite(lp) else -np.inf
scale = np.r_[1e-5, 1e-8, 1e-5, 1.0, 1.0, 0.01, 0.003, 0.003, 0.05]
P0 = p_best + scale * rng.standard_normal((nw, ndim))
sm = emcee.EnsembleSampler(nw, ndim, lnp); sm.run_mcmc(P0, a.steps, progress=False)
ch = sm.get_chain(discard=a.steps // 2, thin=10, flat=True)
try: tau = float(np.max(sm.get_autocorr_time(tol=0)))
except Exception: tau = float('nan')
e_s = ch[:, 6] ** 2 + ch[:, 7] ** 2; w_s = np.arctan2(ch[:, 7], ch[:, 6])
AU_MIN = 1.495978707e8 / 299792.458 / 60          # light-minutes per AU
def q(x): return [float(v) for v in np.percentile(x, [2.5, 16, 50, 84, 97.5])]
summ = dict(tic=s['tic'], tag=a.tag, before=a.before, n=len(T), n_main=int((sec == 0).sum()), n_second=int(sec.sum()),
            span_days=float(span), t_first=float(T.min()), t_last=float(T.max()),
            best=dict(zip(L.NAMES[:8], [float(v) for v in r.x])), best_e=float(L.ew(r.x)[0]), best_w=float(L.ew(r.x)[1]),
            chi2=float(chi2), dof=int(dof), chi2_straight=chi2_lin, chi2_parabola=chi2_quad,
            period_scan=[[float(x), float(y)] for x, y in scan], autocorr_steps=tau, steps=a.steps, walkers=nw,
            post=dict(P2_days=q(ch[:, 3]), P2_years=q(ch[:, 3] / 365.25), A_min=q(ch[:, 5]), e=q(e_s), w_rad=q(w_s), tp=q(ch[:, 4]),
                      jitter_min=q(np.exp(ch[:, 8])), a12sini_AU=q(ch[:, 5] / AU_MIN),
                      fm_Msun=q((ch[:, 5] / AU_MIN) ** 3 / (ch[:, 3] / 365.25) ** 2)))
dump(summ, os.path.join(s['data'], f'fit_{a.tag}.json'))
np.save(os.path.join(WORK, f"{s['key']}_chain_{a.tag}.npy"), ch)
idx = rng.choice(len(ch), min(2000, len(ch)), replace=False)
pd.DataFrame(ch[idx], columns=L.NAMES).to_csv(os.path.join(s['data'], f'posterior_{a.tag}.csv'), index=False, float_format='%.9g')
print(json.dumps({k: summ[k] for k in ('n', 'span_days', 'chi2', 'dof', 'chi2_straight', 'chi2_parabola', 'best_e', 'autocorr_steps')}, default=float))
print(json.dumps(summ['post'], default=float))
