"""Step 5: injection-recovery (TESScut slice 2: fakes go into the s02_tesscut.py light curves). Fake planet transits (boxes averaged over each cadence's exposure in s03_search.run_star)
put into the real full-frame of random sample stars, then the unchanged search. Hot subdwarf: M = 0.47 Msun, R = 0.20 Rsun
(canonical sdB; the catalogue has no radii). Usage: s05_inject.py N SEED"""
import sys, os, numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import s03_search as S
from multiprocessing import Pool
RSUN_RE = 109.1; M, R = 0.47, 0.20

def one(job):
    tic, P, rp_re, b, seed = job
    rng = np.random.default_rng(seed); Rp = rp_re / RSUN_RE
    a = (M * (P / 365.25) ** 2) ** (1 / 3) * 215.03
    chord = np.sqrt(max((R + Rp) ** 2 - (b * R) ** 2, 0))
    D = P / np.pi * np.arcsin(min(chord / a, 1)); depth = min(1.0, (Rp / R) ** 2)
    t0 = rng.uniform(0, P) + 1325.0
    tic_, pk, ev, st = S.run_star(tic, inj=(P, t0, D, depth))
    pk = [p for p in (pk or []) if p['kind'] == 'real']
    rec = dict(tic=tic, P=P, rp_re=rp_re, b=b, dur_min=D * 1440, depth=depth, nsec=(st or {}).get('nsec', 0), noise=(st or {}).get('noise'))
    if pk:
        best = None
        for p in pk:
            r = p['P'] / P
            for n, m in [(1, 1), (1, 2), (2, 1), (1, 3), (3, 1), (2, 3), (3, 2)]:
                if abs(r - n / m) < 0.002 * n / m and (best is None or p['sde'] > best['sde']):
                    best = dict(sde=p['sde'], ratio=f'{n}/{m}', rank=p['rank'], Q=p['Q'], Q_other=p.get('Q_other'),
                                width_min=p['width_min'], persec=p['persec'], Pfound=p['P'])
        rec['top_sde'] = pk[0]['sde']; rec.update({'rec_' + k: v for k, v in (best or {}).items()})
    return rec

if __name__ == '__main__':
    N, seed = int(sys.argv[1]), int(sys.argv[2]); rng = np.random.default_rng(seed)
    m = pd.read_csv(os.environ.get('SAMPLE', './sample.csv')); m = m[m.tic.isin(set(int(x) for x in open('tics.txt').read().split()))]
    pick = m.sample(N, random_state=seed, replace=N > len(m))
    jobs = [(int(r.tic), float(np.exp(rng.uniform(np.log(0.06), np.log(4.5)))), float(rng.choice([0.8, 1.5, 3, 6, 11])),
             float(rng.uniform(0, 0.8)), int(rng.integers(1e9))) for r in pick.itertuples()]
    with Pool(int(os.environ.get('NPROC', 4))) as pool:
        out = list(pool.imap_unordered(one, jobs, chunksize=2))
    os.makedirs('results', exist_ok=True)
    pd.DataFrame(out).to_csv(f'results/inject_{seed}.csv', index=False); print('done', len(out))
