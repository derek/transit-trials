import numpy as np, pandas as pd, glob, sys
from astropy.io import fits
from scipy.optimize import least_squares
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt

C_AU_DAY = 173.1446  # AU per day (speed of light)

def crowd(tic):
    out = {}
    for f in glob.glob(f'lc/{tic}_s*.fits'):
        h = fits.getheader(f, 1); out[int(f.split('_s')[-1][:3])] = (h.get('CROWDSAP'), h.get('FLFRCSAP'))
    return out

def binsec(lab, d):
    a = d[lab]; sec = d[lab + '_sec']; good = a[:, 7].astype(bool)
    df = pd.DataFrame({'sec': sec, 'T': a[:, 1], 'oc': a[:, 6] * 1440, 'e': a[:, 2] * 1440, 'dep': a[:, 3]})[good]
    g = df.groupby('sec').apply(lambda x: pd.Series({'T': x['T'].mean(), 'oc': np.average(x.oc, weights=1 / x.e ** 2),
                                                     'e': max(1 / np.sqrt((1 / x.e ** 2).sum()), x.oc.std() / np.sqrt(len(x))) if len(x) > 1 else x.e.iloc[0],
                                                     'dep': x.dep.median(), 'n': len(x)}))
    return g[g.n >= 1]

def kepler(M, e):
    E = M.copy()
    for _ in range(50): E = E - (E - e * np.sin(E) - M) / (1 - e * np.cos(E))
    return E

def ltte(T, P2, Tp, A, e, w):
    # Irwin 1952: delay = A/sqrt(1-e^2 cos^2 w) * [ (1-e^2)/(1+e cos v) sin(v+w) + e sin w ]
    M = 2 * np.pi * (T - Tp) / P2
    E = kepler(np.mod(M, 2 * np.pi), e)
    v = 2 * np.arctan2(np.sqrt(1 + e) * np.sin(E / 2), np.sqrt(1 - e) * np.cos(E / 2))
    return A * ((1 - e ** 2) / (1 + e * np.cos(v)) * np.sin(v + w) + e * np.sin(w))  # A = a12 sin i / c (min)

def fit_ltte(T, y, e, Pgrid):
    best = None
    T0 = T.mean()
    for P2 in Pgrid:
        for ee in (0.05, 0.5):
            for w in (0.5, 3.5):
                for tp in np.linspace(0, P2, 3, endpoint=False):
                    def r(p):
                        P2_, tp_, A, e_, w_, c0, c1 = p
                        return (y - (c0 + c1 * (T - T0) + ltte(T, P2_, T0 + tp_, A, np.clip(e_, 0, 0.95), w_))) / e
                    try:
                        s = least_squares(r, [P2, tp, np.ptp(y) / 2, ee, w, 0, 0],
                                          bounds=([P2 * 0.6, -1e5, 0, 0, -10, -1e3, -1], [P2 * 1.6, 1e5, 1e3, 0.9, 10, 1e3, 1]), max_nfev=300)
                    except Exception:
                        continue
                    if best is None or s.cost < best.cost: best = s
    return best

if __name__ == '__main__':
    tic = int(sys.argv[1]); P1 = float(sys.argv[2]) if len(sys.argv) > 2 else None
    d = np.load(f'etv/{tic}.npz')
    cr = crowd(tic)
    G = {lab: binsec(lab, d) for lab in ('p', 's') if lab in d}
    print('sector  T     p_oc   p_e   s_oc   s_e   p-s    dep_p  CROWDSAP')
    for sc in G['p'].index:
        p = G['p'].loc[sc]; s = G['s'].loc[sc] if 's' in G and sc in G['s'].index else None
        print(f"{int(sc):4d} {p['T']:8.1f} {p.oc:6.2f} {p.e:5.2f} " + (f"{s.oc:6.2f} {s.e:5.2f} {p.oc - s.oc:6.2f}" if s is not None else ' ' * 20) + f"  {p.dep:.3f}  {cr.get(int(sc), (None,))[0]}")
    # LTTE fit to primary (+secondary if present, common)
    gp = G['p']
    T = gp['T'].values; y = gp.oc.values; e = gp.e.values
    if 's' in G:
        gs = G['s']; T = np.r_[T, gs['T'].values]; y = np.r_[y, gs.oc.values - np.median(gs.oc - gp.oc.reindex(gs.index)).item() if False else gs.oc.values]; e = np.r_[e, gs.e.values]
    span = T.max() - T.min()
    s = fit_ltte(T, y, e, np.exp(np.linspace(np.log(60), np.log(3 * span), 16)))
    P2, tp, A, ee, w, c0, c1 = s.x
    chi = 2 * s.cost; n = len(y)
    X = np.vstack([np.ones_like(T), T - T.mean()]).T
    cl, *_ = np.linalg.lstsq(X / e[:, None], y / e, rcond=None); chil = np.sum(((y - X @ cl) / e) ** 2)
    a12 = A / 1440 * C_AU_DAY  # AU
    fm = a12 ** 3 / (P2 / 365.25) ** 2
    print(f'LTTE fit: P2={P2:.1f} d  A={A:.2f} min  e={ee:.2f}  w={w:.2f}  chi2={chi:.1f}/{n - 8}  (linear chi2={chil:.1f}/{n - 2})')
    print(f'   a12 sin i = {a12:.3f} AU ; mass function f(m3) = {fm:.4f} Msun')
    fig, ax = plt.subplots(figsize=(9, 4))
    for lab, c in (('p', 'C0'), ('s', 'C1')):
        if lab in G: ax.errorbar(G[lab]['T'], G[lab].oc - (c0 + c1 * (G[lab]['T'] - T.mean())), G[lab].e, fmt='o', color=c, label=lab)
    tt = np.linspace(T.min() - 100, T.max() + 100, 2000)
    ax.plot(tt, ltte(tt, P2, T.mean() + tp, A, ee, w), 'k-', lw=1)
    ax.set_xlabel('BTJD'); ax.set_ylabel('O-C (min)'); ax.set_title(f'TIC {tic} LTTE P2={P2:.0f} d A={A:.1f} min'); ax.legend()
    fig.savefig(f'plots/ltte_{tic}.png', dpi=90)
