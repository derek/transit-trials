"""How big is the signal a black-hole pair leaves, and where could Gaia DR4 see it?
For a star on a ~P_out orbit round two black holes, N-body integrate, project to Gaia's along-scan axis at the real
sampling of a real star, remove the best plain Keplerian (what an ordinary one-companion fit absorbs), and report the leftover
chi^2 for noise level sigma_eff, plus the gain from letting the orbit drift (precess)."""
import sys, os, json, itertools, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import pair_lib as L
from multiprocessing import Pool
DATA = '/home/user/transit-trials/searches/TTS-0253/data'
STARS = {'bright_BH2': 5870569352746779008, 'faint_BH25': 5842914917272391424}
def sampling(sid):
    import glob
    p = f'{DATA}/eps/{sid}.parquet'
    d = L.load(p); d['t'] = d['t'] - d['t'].min(); return d
def job(a):
    star, Pout, ratio, Mtot, q, incl_mut, Mpl, seedph = a
    d = sampling(STARS[star]) if os.path.exists(f'{DATA}/eps/{STARS[star]}.parquet') else sampling(STARS['bright_BH2'])
    m1 = Mtot / (1 + q); m2 = Mtot - m1; Pin = Pout / ratio
    rng = np.random.default_rng(seedph)
    # stability (Mardling-Aarseth), e_out = 0.3
    a_out = ((Mtot + 1.0) * (Pout / L.YR) ** 2) ** (1 / 3); a_in = (Mtot * (Pin / L.YR) ** 2) ** (1 / 3)
    eo = 0.3; qo = 1.0 / Mtot
    crit = 2.8 * ((1 + qo) * (1 + eo) / (1 - eo) ** 0.5) ** 0.4 * (1 - 0.3 * incl_mut / 180)
    stable = a_out * (1 - eo) / a_in > crit
    tr, _, _ = L.triple_star_track(d['t'], 1.0, m1, m2, Pout, Pin, eo, incl_mut, rng.uniform(), rng.uniform())
    best = None; out = {}
    for orient in range(3):                       # three random sky orientations
        inc, node, om = rng.uniform(30, 150), rng.uniform(0, 360), rng.uniform(0, 360)
        s = L.project(tr, 1.0, inc, node, om, d['psi'])
        # pure single-companion version of the same orbit (inner pair merged into one point mass) as the reference
        dd = dict(d); dd['w'] = s
        k = L.best_kepler(dd, n_starts=10, seed=orient)
        kr = L.local_kepler(dd, k); chi_d = L.drift_fit(dd, kr)
        out[orient] = (kr['chi2'], kr['chi2'] - chi_d)
    return dict(star=star, Pout=Pout, ratio=ratio, Mtot=Mtot, q=q, incl_mut=incl_mut, plx=1.0, a_out=a_out, a_in=a_in, stable=bool(stable),
                a0_mas=float(a_out * Mtot / (Mtot + 1)), nonkep_chi2=[v[0] for v in out.values()], drift_gain=[v[1] for v in out.values()],
                sig_med=float(np.median(d['sig'])), n=len(d['t']))
if __name__ == '__main__':
    jobs = []
    for star in STARS:
        for Pout, ratio, Mtot, q, im in itertools.product((700, 1300), (5, 8, 15, 40), (10.0, 25.0), (1.0, 0.3), (0.0, 60.0)):
            jobs.append((star, Pout, ratio, Mtot, q, im, 0, hash((Pout, ratio, Mtot, q, im)) % 10000))
    with Pool(4) as p: res = p.map(job, jobs, chunksize=2)
    json.dump(res, open(f'{DATA}/grid_results.json', 'w'))
    print(len(res), 'done')
