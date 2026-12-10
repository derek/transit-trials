"""Joint fit of the fast (TTS-0286/0291) and slow (this search) DR4 pair counts (frozen rules in ../PLAN.md). -> ../data/results.json"""
import json, sys, itertools
import numpy as np, pandas as pd
from scipy.interpolate import PchipInterpolator
rng = np.random.default_rng(299)
T = np.load('../data/model_tensors.npz')
EDGES = T['edges']; FG = list(T['fgrid']); AL1 = T['al1']
BRK = [(a1, a2, ab) for a1 in T['b_a1'] for a2 in T['b_a2'] for ab in T['b_ab']]
CO = [0, 0, 1, 1, 2, 2]


class Sample:
    def __init__(self, name, folder, pairs_csv, env):
        self.name, self.env = name, env
        P = pd.read_csv(pairs_csv)
        hid = set(json.load(open(f'{folder}/data/dr4_hidden_partners.json'))['drop_ids'])
        self.pairs = P; self.clean = P[~(P.id1.isin(hid) | P.id2.isin(hid))].reset_index(drop=True)
        cf = json.load(open(f'{folder}/data/dr4_control_fakes.json'))
        self.fk, self.ctrl = cf['fake_recovery'], np.array(cf['control_ordered_counts_per_offset'])
        self.N = np.histogram(self.clean.sep_au.values, bins=EDGES)[0].astype(float)
        self.C, self.F = self.nuis(False)

    def nuis(self, draw):
        C = np.zeros(6); F = np.zeros(6)
        for c in range(3):
            b = c + 1; nf, rec = self.fk[b]['fakes'], self.fk[b]['recovered']
            frac = rng.binomial(nf, rec / nf) / nf if draw else rec / nf
            nreal = int((self.pairs.bin == b).sum()); kept = int((self.clean.bin == b).sum())
            hs = rng.binomial(nreal, kept / nreal) / nreal if draw else kept / nreal
            tot = self.ctrl[:, b].sum(); fa = (rng.poisson(tot) if draw else tot) / 4 / 2
            for j in (2 * c, 2 * c + 1):
                C[j] = frac * hs; F[j] = fa * hs / 2
        return C, F

    def false_share(self):
        return [float(self.F[2 * c:2 * c + 2].sum() / max(self.N[2 * c:2 * c + 2].sum(), 1)) for c in range(3)]


def deviance(N, mu):
    mu = np.maximum(mu, 1e-12)
    return 2 * np.sum(mu - N + np.where(N > 0, N * np.log(np.maximum(N, 1e-12) / mu), 0.0), axis=-1)


def fitA(N, C, F, I):
    """I [G,6] -> deviance [G] and mu [G,6] with a free amplitude per grid point."""
    X = C[None, :] * I
    A = np.maximum((N.sum() - F.sum()) / np.maximum(X.sum(1), 1e-30), 1e-30)
    for _ in range(40):
        mu = A[:, None] * X + F[None, :]
        g = ((N / mu - 1) * X).sum(1); h = -(N * X ** 2 / mu ** 2).sum(1)
        A = np.maximum(A - g / np.minimum(h, -1e-30), 1e-30)
    mu = A[:, None] * X + F[None, :]
    return deviance(N[None, :], mu), mu


def grids(env_fast, env_slow, hyp):
    """Model integrals [G,6] for fast and slow, same parameter grid. Returns (If, Is, labels)."""
    If, Is, lab = [], [], []
    if hyp == 'init':
        a, b = T[f'broken|{env_fast}|0.0'], T[f'broken|{env_slow}|0.0']
        return a, b, [dict(a1=float(x), a2=float(y), ab=float(z), f=0.0) for x, y, z in BRK]
    if hyp == 'dm':
        for k, f in enumerate(FG):
            If.append(T[f'single|{env_fast}|{f}']); Is.append(T[f'single|{env_slow}|{f}'])
            lab += [dict(alpha=float(al), f=float(f)) for al in AL1]
        return np.concatenate(If), np.concatenate(Is), lab
    if hyp == 'both':
        for f in FG:
            If.append(T[f'broken|{env_fast}|{f}']); Is.append(T[f'broken|{env_slow}|{f}'])
            lab += [dict(a1=float(x), a2=float(y), ab=float(z), f=float(f)) for x, y, z in BRK]
        return np.concatenate(If), np.concatenate(Is), lab
    if hyp == 'null':
        return T[f'single|{env_fast}|0.0'], T[f'single|{env_slow}|0.0'], [dict(alpha=float(al), f=0.0) for al in AL1]


def joint_fit(S, hyp, env_slow, Ns=None, Cs=None, Fs=None):
    Sf, Ss = S
    If, Is, lab = grids('fast', env_slow, hyp)
    Nf, Ns_ = (Sf.N, Ss.N) if Ns is None else Ns
    Cf, Cs_ = (Sf.C, Ss.C) if Cs is None else Cs
    Ff, Fs_ = (Sf.F, Ss.F) if Fs is None else Fs
    df, muf = fitA(Nf, Cf, Ff, If); ds, mus = fitA(Ns_, Cs_, Fs_, Is)
    d = df + ds; g = int(np.argmin(d))
    return float(d[g]), lab[g], muf[g], mus[g], d, lab


def boot_p(S, hyp, env_slow, B=200):
    d0, lab, muf, mus, _, _ = joint_fit(S, hyp, env_slow)
    Sf, Ss = S; ds = []
    for _ in range(B):
        draws = [s.nuis(True) for s in S]
        Nb = [rng.poisson(np.maximum((mu - s.F) / s.C * dr[0] + dr[1], 0)).astype(float) for mu, s, dr in zip((muf, mus), S, draws)]
        ds.append(joint_fit(S, hyp, env_slow, Ns=(Nb[0], Nb[1]))[0])
    return d0, float((np.array(ds) >= d0).mean()), float(np.percentile(ds, 95))


def alone(s, env):
    I = T[f'single|{env}|0.0']; d, mu = fitA(s.N, s.C, s.F, I); k = int(np.argmin(d))
    ds = []
    for _ in range(300):
        C, F = s.nuis(True); Nb = rng.poisson(np.maximum((mu[k] - s.F) / s.C * C + F, 0)).astype(float)
        ds.append(float(fitA(Nb, s.C, s.F, I)[0].min()))
    return {'deviance': float(d[k]), 'alpha': float(AL1[k]), 'p_bootstrap': float((np.array(ds) >= d[k]).mean()), 'mu': mu[k].tolist(),
            'resid_sigma': ((s.N - mu[k]) / np.sqrt(np.maximum(mu[k], 1e-9))).tolist()}


def profile_f(S, env_slow):
    d, lab, _, _, dall, labs = joint_fit(S, 'dm', env_slow)
    D = []
    for f in FG:
        D.append(min(dall[i] for i, l in enumerate(labs) if l['f'] == f))
    p = PchipInterpolator(FG, D); xs = np.linspace(0, 1, 2001); v = p(xs); k = int(np.argmin(v))
    over = np.where((xs > xs[k]) & (v - v[k] > 2.71))[0]
    return {'D_by_f': dict(zip(map(str, FG), map(float, D))), 'f_best': float(xs[k]), 'f95_upper': float(xs[over[0]]) if len(over) else None}


if __name__ == '__main__':
    fast = Sample('fast', '../../TTS-0286', '../../TTS-0286/data/dr4_pairs.csv', 'fast')
    slow = Sample('slow', '..', '../data/dr4_pairs.csv', 'slow')
    out = {'counts': {'fast': fast.N.tolist(), 'slow': slow.N.tolist()}, 'false_share_slow': slow.false_share(), 'false_share_fast': fast.false_share(),
           'C_slow': slow.C.tolist(), 'C_fast': fast.C.tolist(), 'F_slow': slow.F.tolist()}
    out['alone'] = {'fast': alone(fast, 'fast'), 'slow': alone(slow, 'slow')}
    res = {}
    for env in ['slow', 'slow_rho0.05', 'slow_rho0.2', 'slow_T3', 'slow_T8']:
        B = 200 if env == 'slow' else 100
        r = {}
        for hyp in ['init', 'dm']:
            d, p, p95 = boot_p((fast, slow), hyp, env, B)
            d_, lab, muf, mus, _, _ = joint_fit((fast, slow), hyp, env)
            r[hyp] = {'deviance': d, 'p_bootstrap': p, 'deviance_95pct_of_boot': p95, 'best': lab, 'mu_fast': muf.tolist(), 'mu_slow': mus.tolist(),
                      'resid_fast': ((fast.N - muf) / np.sqrt(np.maximum(muf, 1e-9))).tolist(), 'resid_slow': ((slow.N - mus) / np.sqrt(np.maximum(mus, 1e-9))).tolist()}
        r['both_deviance'] = joint_fit((fast, slow), 'both', env)[0]
        r['null_deviance'] = joint_fit((fast, slow), 'null', env)[0]
        r['profile_f'] = profile_f((fast, slow), env)
        r['delta_dm_minus_init'] = r['dm']['deviance'] - r['init']['deviance']
        res[env] = r
        print(env, {k: (round(v['deviance'], 1), v['p_bootstrap']) for k, v in r.items() if k in ('init', 'dm')}, 'both', round(r['both_deviance'], 1), 'null', round(r['null_deviance'], 1), flush=True)
    out['joint'] = res
    json.dump(out, open('../data/results.json', 'w'), indent=1)
