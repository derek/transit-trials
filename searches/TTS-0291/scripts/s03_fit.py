"""Fit the disruption model to the DR4 pair counts and compute limits (PLAN.md).  python3 s03_fit.py -> ../data/results.json + figures"""
import json, sys
import numpy as np, pandas as pd
from scipy.interpolate import PchipInterpolator
from scipy.stats import chi2
sys.path.insert(0, '.')
K = 4.74047
rng = np.random.default_rng(291)
T = '../../TTS-0286/data/'
mod = json.load(open('../data/model_bins.json'))
EDGES = np.array(mod['edges']); ALPHAS = np.array(mod['alphas'])
MASSES = [10, 30, 100, 300, 1000, 3000, 10000]; FGRID = [0.01, 0.03, 0.1, 0.3, 1.0]
RUNS = {(r['scenario'], r['M'], r['f']): np.array(r['I']) for r in mod['runs']}     # [alpha, bin]

# ---------- data
pairs = pd.read_csv(T + 'dr4_pairs.csv')
drop = set(json.load(open(T + 'dr4_hidden_partners.json'))['drop_ids'])
clean = pairs[~(pairs.id1.isin(drop) | pairs.id2.isin(drop))].reset_index(drop=True)
cf = json.load(open(T + 'dr4_control_fakes.json'))
fk = cf['fake_recovery']; ctrl = np.array(cf['control_ordered_counts_per_offset'])          # offsets x 5 coarse bins
# coarse bins 1,2,3 of the pilot = 3e3-1e4, 1e4-3e4, 3e4-1e5 -> sub-bins (0,1),(2,3),(4,5)
CO = [0, 0, 1, 1, 2, 2]; PB = [1, 1, 2, 2, 3, 3]


def counts(df):
    s = df.sep_au.values
    return np.histogram(s, bins=EDGES)[0].astype(float)


def nuisance(draw):
    """completeness C and expected false pairs F per sub-bin (point estimate or one random draw)."""
    C = np.zeros(6); F = np.zeros(6)
    for c in range(3):
        b = c + 1
        nf, rec = fk[b]['fakes'], fk[b]['recovered']
        frac = (rng.binomial(nf, rec / nf) / nf) if draw else rec / nf
        nreal = int(((pairs.bin == b)).sum()); kept = int(((clean.bin == b)).sum())
        hs = (rng.binomial(nreal, kept / nreal) / nreal) if draw else kept / nreal
        tot = ctrl[:, b].sum()
        fa = (rng.poisson(tot) if draw else tot) / 4 / 2          # mean per sky, chance pair seen twice
        for j in (2 * c, 2 * c + 1):
            C[j] = frac * hs; F[j] = fa * hs / 2
    return C, F


# ---------- fit
def deviance(N, mu):
    mu = np.maximum(mu, 1e-12)
    t = np.where(N > 0, N * np.log(np.maximum(N, 1e-12) / mu), 0.0)
    return 2 * np.sum(mu - N + t, axis=-1)


def fit(N, C, F, I, tilt=0.0):
    """I: [alpha, bin]. Free A per alpha (Newton), best alpha on the grid. Returns (deviance, alpha, mu)."""
    u = np.linspace(-0.5, 0.5, 6) * 0 + (np.log(np.sqrt(EDGES[:-1] * EDGES[1:])) - np.log(np.sqrt(EDGES[0] * EDGES[-1]))) / (np.log(EDGES[-1] / EDGES[0]))
    Ct = C * np.exp(tilt * u)
    X = Ct[None, :] * I                                      # [alpha, bin]
    A = np.maximum((N.sum() - F.sum()) / np.maximum(X.sum(1), 1e-30), 1e-30)
    for _ in range(40):
        mu = A[:, None] * X + F[None, :]
        g = ((N / mu - 1) * X).sum(1)
        h = -(N * X ** 2 / mu ** 2).sum(1)
        A = np.maximum(A - g / np.minimum(h, -1e-30), 1e-30 * 1)
    mu = A[:, None] * X + F[None, :]
    d = deviance(N[None, :], mu)
    k = int(np.argmin(d))
    return float(d[k]), float(ALPHAS[k]), mu[k]


def profile(N, C, F, scen, M, tilt=0.0, dmscale=1.0):
    """deviance vs f for one scenario and mass; returns f-grid, D(f), 95% one-sided upper limit on f."""
    fs = [0.0] + FGRID
    D = []
    for f in fs:
        I = RUNS[(scen, 0 if f == 0 else M, f)]
        D.append(fit(N, C, F, I, tilt)[0])
    D = np.array(D)
    fe = np.array(fs) * dmscale                              # rho_dm x0.5 -> same disruption at twice the f
    p = PchipInterpolator(fe, D)
    xs = np.linspace(0, fe[-1], 4001)
    Dv = p(xs); k = int(np.argmin(Dv)); lim = None
    over = np.where((xs > xs[k]) & (Dv - Dv[k] > 2.71))[0]
    if len(over): lim = float(xs[over[0]])
    return fe, D, lim, float(Dv.min()), float(xs[k])


def pois95(n):
    from scipy.stats import chi2 as c
    return [float(c.ppf(0.025, 2 * n) / 2) if n > 0 else 0.0, float(c.ppf(0.975, 2 * (n + 1)) / 2)]


def analyse(df, label):
    N = counts(df); C, F = nuisance(False)
    res = {'label': label, 'n_pairs': int(N.sum()), 'counts': N.tolist(), 'counts95': [pois95(int(n)) for n in N],
           'C': C.tolist(), 'F': F.tolist(), 'corrected_counts': ((N - F) / C).tolist()}
    d0, al0, mu0 = fit(N, C, F, RUNS[('fiducial', 0, 0.0)])
    # parametric bootstrap p-value (nuisance redrawn, fit with the point estimates)
    B = 400; ds = []
    for _ in range(B):
        Cb, Fb = nuisance(True)
        # data drawn from the best null fit, scaled to the redrawn C and F
        mub = (mu0 - F) / C * Cb + Fb
        Nb = rng.poisson(mub).astype(float)
        ds.append(fit(Nb, C, F, RUNS[('fiducial', 0, 0.0)])[0])
    ds = np.array(ds)
    res['null'] = {'deviance': d0, 'alpha': al0, 'p_bootstrap': float((ds >= d0).mean()), 'p_chi2_4dof': float(chi2.sf(d0, 4)),
                   'mu': mu0.tolist(), 'resid_sigma': ((N - mu0) / np.sqrt(np.maximum(mu0, 1e-9))).tolist(),
                   'bootstrap_deviance_95pct': float(np.percentile(ds, 95))}
    lim = {}
    for scen in ['fiducial', 'T6', 'T12', 'rhostar0.005', 'rhostar0.05', 'mtot0.8', 'mtot1.6', 'rhodm0.5']:
        for tilt in ([0.0, 0.30, -0.30] if scen in ('fiducial', 'rhodm0.5') else [0.0]):
            sc = 'fiducial' if scen == 'rhodm0.5' else scen
            for M in MASSES:
                fe, D, l, Dmin, fbest = profile(N, C, F, sc, M, tilt, 2.0 if scen == 'rhodm0.5' else 1.0)
                lim[f'{scen}|tilt{tilt:+.2f}|M{M}'] = {'f95': l, 'D_f0': float(D[0]), 'D_min': Dmin, 'f_best': fbest,
                                                      'improvement_over_null': float(D[0] - Dmin)}
    res['limits'] = lim
    return res


if __name__ == '__main__':
    out = {'all': analyse(clean, 'all pairs, 3e3-1e5 AU, DR4, hidden partners dropped')}
    # age check
    try:
        pm = pd.read_csv('../data/dr4_pair_star_pm.csv').set_index('source_id')
        v = lambda ids: K * np.hypot(pm.loc[ids, 'pmra'].values, pm.loc[ids, 'pmdec'].values) / pm.loc[ids, 'parallax'].values
        vp = 0.5 * (v(clean.id1.values) + v(clean.id2.values))
        old = clean[vp >= 200]; young = clean[vp < 200]
        out['older'] = analyse(old, 'speed >= 200 km/s'); out['younger'] = analyse(young, 'speed 85-200 km/s')
        out['age_note'] = {'n_older': len(old), 'n_younger': len(young)}
    except Exception as e:
        out['age'] = f'unmeasured: {e}'
    json.dump(out, open('../data/results.json', 'w'), indent=1)
    for k in ('all', 'older', 'younger'):
        if k in out:
            r = out[k]; print(k, r['n_pairs'], 'null dev', round(r['null']['deviance'], 2), 'alpha', r['null']['alpha'], 'p', r['null']['p_bootstrap'])
            print('  counts', r['counts']); print('  resid sigma', np.round(r['null']['resid_sigma'], 2))
            print('  limit f95 M=100/1000 fiducial', r['limits']['fiducial|tilt+0.00|M100']['f95'], r['limits']['fiducial|tilt+0.00|M1000']['f95'])
