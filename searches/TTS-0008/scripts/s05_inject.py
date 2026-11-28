"""Step 5: injection-recovery. Fake planet transits (exposure-integrated boxes) put into the real
2-min light curves of random sample stars, then the unchanged search. Usage: s05_inject.py N SEED"""
import sys, os, json, numpy as np, pandas as pd
sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
import s03_search as S
from multiprocessing import Pool
RSUN_RE = 109.1
def r_wd(M):  # Nauenberg 1972 mass-radius relation, Rsun
    M = np.clip(M, 0.2, 1.3); mch = 1.44
    return 0.0112 * np.sqrt((mch / M) ** (2 / 3) - (M / mch) ** (2 / 3))

def one(job):
    tic, P, rp_re, b, M, seed = job
    rng = np.random.default_rng(seed)
    R = r_wd(M); Rp = rp_re / RSUN_RE
    a = (M * (P / 365.25) ** 2) ** (1 / 3) * 215.03           # Rsun
    chord = np.sqrt(max((R + Rp) ** 2 - (b * R) ** 2, 0))
    D = P / np.pi * np.arcsin(min(chord / a, 1))
    depth = min(1.0, (Rp / R) ** 2)
    # exposure integration of a box: effective duration >= 2 min, depth scaled by in-transit fraction
    cad = 2 / 1440
    dep_eff = depth * min(1.0, D / cad); D_eff = max(D, cad)
    t0 = rng.uniform(0, P) + 1325.0
    tic_, pk, ev, st = S.run_star(tic, inj=(P, t0, D_eff, dep_eff))
    pk = [p for p in (pk or []) if p['kind'] == 'real']
    rec = dict(tic=tic, P=P, rp_re=rp_re, b=b, M=M, R_wd=R, dur_min=D * 1440, depth=depth, nsec=st.get('nsec', 0), noise=st.get('noise'))
    if pk:
        best = None
        for p in pk:
            r = p['P'] / P
            for n, m in [(1, 1), (1, 2), (2, 1), (1, 3), (3, 1), (2, 3), (3, 2)]:
                if abs(r - n / m) < 0.002 * n / m:
                    if best is None or p['sde'] > best['sde']:
                        best = dict(sde=p['sde'], ratio=f'{n}/{m}', rank=p['rank'], Q=p['Q'], Q_other=p.get('Q_other'), width_min=p['width_min'], persec=p['persec'], Pfound=p['P'])
        rec['top_sde'] = pk[0]['sde']
        rec.update({'rec_' + k: v for k, v in (best or {}).items()})
    return rec

if __name__ == '__main__':
    N, seed = int(sys.argv[1]), int(sys.argv[2]); rng = np.random.default_rng(seed)
    m = pd.read_csv('./wd_sample.csv'); m = m[(m.Gmag < 17) & m.tmag_ok].drop_duplicates('tic')
    m = m[m.tic.isin(list(S.SECS))]
    pick = m.sample(N, random_state=seed)
    jobs = [(int(r.tic), float(np.exp(rng.uniform(np.log(0.2), np.log(3.7)))), float(rng.choice([0.5, 0.8, 1.2, 2, 4, 11])),
             float(rng.uniform(0, 0.8)), float(r.MassH) if np.isfinite(r.MassH) else 0.6, int(rng.integers(1e9))) for r in pick.itertuples()]
    with Pool(int(os.environ.get('NPROC', 4))) as pool:
        out = list(pool.imap_unordered(one, jobs, chunksize=2))
    pd.DataFrame(out).to_csv(f'results/inject_{seed}.csv', index=False); print('done', len(out))
