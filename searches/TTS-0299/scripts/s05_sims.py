"""Break-up simulations for both samples (PLAN.md) -> ../data/model_tensors.npz.
Per run (sample environment, share f of dark objects of 1000 Msun) the model integral per separation bin for
 (a) single starting slope alpha 1.0..2.2 (step 0.05) and (b) broken starting slope (alpha1 1.0..2.0 step 0.1, alpha2 1.0..3.0 step 0.2,
 break 1e4, 1.5e4, 2e4, 3e4, 5e4 AU).  N = 40000 binaries per run."""
import sys, itertools, time
import numpy as np
from multiprocessing import Pool
sys.path.insert(0, '.')
import disrupt as D

EDGES = np.array([3000, 5477.2256, 10000, 17320.508, 30000, 54772.256, 100000.0])
AL1 = np.round(np.arange(1.0, 2.2001, 0.05), 3)
B_A1 = np.round(np.arange(1.0, 2.0001, 0.1), 3); B_A2 = np.round(np.arange(1.0, 3.0001, 0.2), 3); B_AB = [1e4, 1.5e4, 2e4, 3e4, 5e4]
FGRID = [0.0, 0.01, 0.03, 0.1, 0.3, 1.0]
ENV = {'fast': (0.02, 10.0), 'slow': (0.1, 5.0), 'slow_rho0.05': (0.05, 5.0), 'slow_rho0.2': (0.2, 5.0), 'slow_T3': (0.1, 3.0), 'slow_T8': (0.1, 8.0)}
N = 40000


def tensors(a0, sv, s):
    ok = sv & (s >= EDGES[0]) & (s < EDGES[-1]); b = np.digitize(s[ok], EDGES) - 1
    def integ(w):
        return np.bincount(b, weights=w[ok], minlength=6)[:6] / w.sum()
    single = np.array([integ(a0 ** (1 - al)) for al in AL1])
    broken = []
    for a1, a2, ab in itertools.product(B_A1, B_A2, B_AB):
        broken.append(integ(np.where(a0 < ab, a0 ** (1 - a1), ab ** (a2 - a1) * a0 ** (1 - a2))))
    return single, np.array(broken)


def run(job):
    env, f, seed = job
    rs, T = ENV[env]
    a0, sv, s = D.simulate(N, T, rs, 0.008, f, 1000.0, 1.2, seed)
    sg, br = tensors(a0, sv, s)
    return env, f, sg, br


if __name__ == '__main__':
    jobs = [(e, f, 5000 + 10 * i + k) for i, e in enumerate(ENV) for k, f in enumerate(FGRID)]
    t = time.time()
    with Pool(4) as p:
        res = list(p.imap_unordered(run, jobs, chunksize=1))
    out = {}
    for env, f, sg, br in res:
        out[f'single|{env}|{f}'] = sg; out[f'broken|{env}|{f}'] = br
    np.savez_compressed('../data/model_tensors.npz', **out, al1=AL1, b_a1=B_A1, b_a2=B_A2, b_ab=np.array(B_AB), edges=EDGES, fgrid=np.array(FGRID))
    print('done', len(res), round(time.time() - t))
