"""Injection-recovery: put 3 fake transits into every real light curve, rerun search + gates.
Fake transits: trapezoids (ingress = 15% of duration), depth 300-5000 ppm (log-uniform),
duration 3-12 h, at random times inside the star's own data. Writes inj_table.csv,
events_injected.csv, meta_injected.csv and bins/injected/."""
import sys, numpy as np, pandas as pd
import search as S
from multiprocessing import Pool

rng = np.random.default_rng(20261126)


def trap(t, tc, dur, dep):
    x = np.abs(t - tc); ing = 0.15 * dur
    y = np.where(x < dur / 2 - ing, 1.0, np.clip((dur / 2 - x) / ing, 0, 1))
    return dep * y


def plan(tic):
    d = S.load(tic); t = d['time']
    tcs = rng.choice(t, 3, replace=False)
    deps = np.exp(rng.uniform(np.log(300e-6), np.log(5000e-6), 3))
    durs = rng.uniform(3, 12, 3) / 24.
    return [dict(tic=tic, tc=float(a), dep=float(b), dur=float(c)) for a, b, c in zip(tcs, deps, durs)]


def one(args):
    tic, inj = args
    f = lambda t: 1 - sum(trap(t, i['tc'], i['dur'], i['dep']) for i in inj)
    return S.run_star(tic, 'injected', inject=f)


if __name__ == '__main__':
    tics = S.sample()
    P = []
    for t in tics:
        try: P += plan(t)
        except Exception as e: print('skip', t, e)
    I = pd.DataFrame(P); I.to_csv(f'{S.ROOT}/inj_table.csv', index=False)
    jobs = [(t, I[I.tic == t].to_dict('records')) for t in I.tic.unique()]
    with Pool(4) as p: res = p.map(one, jobs)
    E = pd.concat([r[0] for r in res if r[0] is not None and len(r[0])])
    M = pd.DataFrame([r[1] for r in res])
    E.to_csv(f'{S.ROOT}/events_injected.csv', index=False); M.to_csv(f'{S.ROOT}/meta_injected.csv', index=False)
    print('injected', len(I), 'fakes;', len(E), 'events')
