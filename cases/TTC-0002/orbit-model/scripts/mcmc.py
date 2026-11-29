"""Sampling of the full model (emcee, 40 walkers, all 18 parameters, l3 >= 0), errors scaled so the best fit has
reduced chi2 1. Starts in a small ball round best_fit.json using the Jacobian errors (best_fit_errors.json).
Every 10th step is appended to $T3_WORK/chain.npy (walkers x steps x parameters) so a stopped run keeps its work.
Usage: mcmc.py <seconds> [processes].  Summary: summary.py"""
from common import *
import emcee
from multiprocessing import Pool
best = json.load(open(BEST)); E = json.load(open(os.path.join(DATA, 'best_fit_errors.json')))
S2 = E['reduced_chi2']
x0 = np.array([best[n] for n in N]); sig = np.array([E['errors_scaled'].get(n, 0.003) for n in N])
lo = np.array([LO[n] for n in N]); hi = np.array([HI[n] for n in N]); lo[N.index('l3')] = 0.0
def lnp(x):
    if np.any(x < lo) or np.any(x > hi): return -np.inf
    try: r = m.resid(x)
    except Exception: return -np.inf
    c = np.sum(r**2)/S2+np.sum(pr(x)**2)
    return -0.5*c if np.isfinite(c) else -np.inf
if __name__ == '__main__':
    budget = float(sys.argv[1]); npr = int(sys.argv[2]) if len(sys.argv) > 2 else 4
    nw = 40; rng = np.random.default_rng(7)
    p0 = x0+0.3*sig*rng.standard_normal((nw, len(N))); p0[:, N.index('l3')] = np.abs(p0[:, N.index('l3')])
    fn = WORK+'/chain.npy'; t0 = time.time(); kept = []; lnps = []
    with Pool(npr) as pool:
        s = emcee.EnsembleSampler(nw, len(N), lnp, pool=pool); st = p0; k = 0
        while time.time()-t0 < budget:
            st = s.run_mcmc(st, 10, progress=False); k += 10
            kept.append(st.coords.copy()); lnps.append(st.log_prob.copy()); s.reset()
            if k % 200 == 0:
                np.save(fn, np.array(kept).transpose(1, 0, 2)); np.save(WORK+'/chain_lnp.npy', np.array(lnps).T)
                print(k, 'steps', round(time.time()-t0), 's, median lnp', round(float(np.median(st.log_prob)), 1), flush=True)
    np.save(fn, np.array(kept).transpose(1, 0, 2)); np.save(WORK+'/chain_lnp.npy', np.array(lnps).T); print('done', k)
