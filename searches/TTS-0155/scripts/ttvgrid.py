"""Which second planets could cause Stutter's (TOI-1434.01) dip-timing shifts?
N-body (TTVFast) fits of the six measured dip times, period bin by period bin."""
import json, sys, time, numpy as np, ttvfast
from ttvfast import models
from scipy.optimize import differential_evolution
from multiprocessing import Pool

TIMES = json.load(open(sys.argv[1]))
MS = float(sys.argv[3]) if len(sys.argv) > 3 else 0.94
ME = 3.003e-6; MJ = 9.546e-4
MB = 6 * ME            # planet b, ~2.1 Earth radii -> ~6 Earth masses (only sets c's TTVs, not b's)
PB = 29.8714
def load(which):
    t = TIMES[which]['times']
    ep = np.array([x['epoch'] for x in t]); tc = np.array([x['tc'][1] for x in t]); er = np.array([x['err_min'] for x in t]) / 1440
    return ep, tc, er

def transits_b(mc, Pc, ec, wc, Mc, eb, wb):
    pl = [models.Planet(MB, PB, eb, 90., 0., wb, 0.), models.Planet(mc, Pc, ec, 90., 0., wc, Mc)]
    r = ttvfast.ttvfast(pl, MS, 1690.0, PB / 40, 3400.0)['positions']
    idx = np.asarray(r[0]); t = np.asarray(r[2])
    t = t[(idx == 0) & (t > 0)]
    return np.sort(t)

def chi2(ep, tc, er, tsim):
    if len(tsim) < ep.max() + 1: return 1e9
    # TTV of the simulation: residual from its own straight line
    n = np.arange(len(tsim)); A = np.vstack([np.ones_like(n), n]).T
    ttv = tsim - A @ np.linalg.lstsq(A, tsim, rcond=None)[0]
    best = 1e9
    for k0 in range(0, len(tsim) - ep.max()):   # which simulated transit is our epoch 0 (the phase of c relative to b)
        model_ttv = ttv[k0 + ep]
        y = tc - model_ttv
        W = 1 / er**2; X = np.vstack([np.ones_like(ep), ep]).T.astype(float)
        beta = np.linalg.solve(X.T @ (X * W[:, None]), X.T @ (W * y))
        c = np.sum(W * (y - X @ beta) ** 2)
        if c < best: best = c
    return best

def hill_ok(mc, Pc, ec, eb):
    a1 = (PB / 365.25) ** (2 / 3) * MS ** (1 / 3); a2 = (Pc / 365.25) ** (2 / 3) * MS ** (1 / 3)
    ai, ao, ei, eo = (a1, a2, eb, ec) if Pc > PB else (a2, a1, ec, eb)
    rh = ((MB + mc) / (3 * MS)) ** (1 / 3) * (ai + ao) / 2
    return (ao * (1 - eo) - ai * (1 + ei)) > 2 * np.sqrt(3) * rh

def objective(x, ep, tc, er, rec):
    lm, Pc, ec, wc, Mc, eb, wb = x
    mc = 10 ** lm * ME
    if not hill_ok(mc, Pc, ec, eb): return 1e6
    try: c = chi2(ep, tc, er, transits_b(mc, Pc, ec, wc, Mc, eb, wb))
    except Exception: return 1e9
    if c < 12: rec.append([float(v) for v in x] + [float(c)])
    return c

def run_bin(args):
    which, lo, hi, seed = args
    ep, tc, er = load(which); rec = []
    b = [(0, np.log10(10 * MJ / ME)), (lo, hi), (0, 0.5), (0, 360), (0, 360), (0, 0.3), (0, 360)]
    r = differential_evolution(objective, b, args=(ep, tc, er, rec), seed=seed, maxiter=100, popsize=12, tol=1e-6, polish=False)
    return dict(lo=lo, hi=hi, chi2=float(r.fun), x=[float(v) for v in r.x], nfev=int(r.nfev), good=rec)

if __name__ == '__main__':
    which = sys.argv[2]
    edges = np.exp(np.linspace(np.log(5), np.log(400), 121))
    jobs = [(which, float(edges[i]), float(edges[i + 1]), 1000 + i) for i in range(len(edges) - 1)]
    t0 = time.time()
    with Pool(4) as p: out = p.map(run_bin, jobs, chunksize=1)
    json.dump(dict(which=which, M_star=MS, m_b_earth=MB / ME, P_b=PB, seconds=time.time() - t0, bins=out), open(f'searches/TTS-0155/data/grid_{which}_{MS}.json', 'w'))
    print('done', time.time() - t0)
