"""Run the disruption grid (PLAN.md) and save, for every run, the model integral per separation bin on an alpha grid.
Usage: python3 s02_mc.py [N] -> ../data/model_bins.json  (N binaries per run, default 20000)"""
import sys, json, time, itertools
import numpy as np
from multiprocessing import Pool
sys.path.insert(0, '.')
import disrupt as D

EDGES = np.array([3000, 5477.2256, 10000, 17320.508, 30000, 54772.256, 100000.0])
ALPHAS = np.round(np.arange(1.0, 2.2001, 0.05), 3)
MASSES = [10, 30, 100, 300, 1000, 3000, 10000]
FGRID = [0.01, 0.03, 0.1, 0.3, 1.0]
# scenario name -> (T_gyr, rho_star, rho_dm, mtot); rho_dm x0.5 is the fiducial runs with f halved (done in the fit)
SCEN = {'fiducial': (10, 0.02, 0.008, 1.2), 'T6': (6, 0.02, 0.008, 1.2), 'T12': (12, 0.02, 0.008, 1.2),
        'rhostar0.005': (10, 0.005, 0.008, 1.2), 'rhostar0.05': (10, 0.05, 0.008, 1.2),
        'mtot0.8': (10, 0.02, 0.008, 0.8), 'mtot1.6': (10, 0.02, 0.008, 1.6),
        'benchmark_disc': (10, 0.1, 0.008, 1.2)}


def integrals(a0, surv, s):
    out = np.zeros((len(ALPHAS), 6))
    ok = surv & (s >= EDGES[0]) & (s < EDGES[-1])
    b = np.digitize(s[ok], EDGES) - 1
    for k, al in enumerate(ALPHAS):
        w = a0[ok] ** (1 - al)
        out[k] = np.bincount(b, weights=w, minlength=6)[:6]
    # normalise by the same weights over all simulated binaries (so f=0 and f>0 are on one scale)
    tot = np.array([np.sum(a0 ** (1 - al)) for al in ALPHAS])
    return out / tot[:, None]


def run(job):
    scen, M, f, n, seed = job
    T, rs, rd, mt = SCEN[scen]
    a0, sv, s = D.simulate(n, T, rs, rd, f, M, mt, seed)
    return scen, M, f, integrals(a0, sv, s).tolist(), float(sv.mean())


if __name__ == '__main__':
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 20000
    jobs, seed = [], 1000
    for scen in SCEN:
        seed += 1; jobs.append((scen, 0, 0.0, n, seed))               # stars + tide only
        if scen == 'benchmark_disc':
            continue
        for M in MASSES:
            for f in FGRID:
                seed += 1; jobs.append((scen, M, f, n, seed))
    t = time.time()
    with Pool(4) as p:
        res = []
        for k, r in enumerate(p.imap_unordered(run, jobs, chunksize=1)):
            res.append(r)
            if k % 20 == 0:
                print(k, len(jobs), round(time.time() - t), flush=True)
    out = {'edges': EDGES.tolist(), 'alphas': ALPHAS.tolist(), 'n_per_run': n,
           'runs': [{'scenario': a, 'M': b, 'f': c, 'I': d, 'survived_fraction': e} for a, b, c, d, e in res]}
    json.dump(out, open('../data/model_bins.json', 'w'))
    print('done', len(res), round(time.time() - t))
