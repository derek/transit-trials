"""Posterior sampling (emcee) around the best fit, for the error ranges quoted on the case page and in
the Gaia DR4 forecast. Flat priors inside the fit bounds; star masses fixed (their effect is a separate
sensitivity test). Usage: mcmc.py NSTEPS NWALKERS NPROC OUT.npz"""
import os
import sys, json, time, numpy as np, emcee
from multiprocessing import Pool
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fit2 import load_data, make_resid, W
from fit import LO, HI, SCALE
D = load_data(); R = make_resid(D, dt=0.1)
def logp(p):
    if np.any(p <= LO) or np.any(p >= HI): return -np.inf
    v = R(p)
    if v[0] >= 999: return -np.inf
    return -0.5 * float(v @ v)
if __name__ == '__main__':
    n, nw, npr, out = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
    best = np.array(json.load(open(W + 'best.json')))
    rng = np.random.default_rng(7); p0 = best + rng.normal(0, 1, (nw, 13)) * SCALE * 0.05
    with Pool(npr) as pool:
        s = emcee.EnsembleSampler(nw, 13, logp, pool=pool)
        t0 = time.time()
        for i, _ in enumerate(s.sample(p0, iterations=n)):
            if (i + 1) % 250 == 0:
                np.savez(out, chain=s.get_chain(), lnp=s.get_log_prob(), acc=s.acceptance_fraction)
                print(i + 1, 'steps %.0fs' % (time.time() - t0), 'acc %.2f' % np.mean(s.acceptance_fraction), 'max lnp %.1f' % s.get_log_prob().max(), flush=True)
    np.savez(out, chain=s.get_chain(), lnp=s.get_log_prob(), acc=s.acceptance_fraction)
    try: print('autocorr', s.get_autocorr_time(quiet=True))
    except Exception as e: print('autocorr n/a', e)
