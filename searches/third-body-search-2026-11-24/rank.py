import numpy as np, pandas as pd, glob, os
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt

S = pd.read_csv('etv_summary.csv')
cat = pd.read_csv('cvz_targets.csv').drop_duplicates('tess_id').set_index('tess_id')

def binned(oc, sig, sec, good, kk, T):
    df = pd.DataFrame({'sec': sec[good], 'oc': oc[good], 'w': 1 / sig[good] ** 2, 'T': T[good]})
    g = df.groupby('sec').apply(lambda x: pd.Series({'T': np.average(x['T'], weights=x.w), 'm': np.average(x.oc, weights=x.w),
                                                     'e': 1 / np.sqrt(x.w.sum()), 'n': len(x),
                                                     'sc': np.std(x.oc) / np.sqrt(len(x))}))
    g['e'] = np.maximum(g.e, g.sc.fillna(0))  # inflate by actual within-sector scatter
    return g[g.n >= 2]

def sinefit(T, y, e, Pmin=40, Pmax=8000):
    best = (np.inf, None)
    span = T.max() - T.min()
    for P in np.exp(np.linspace(np.log(Pmin), np.log(min(Pmax, 3 * span)), 1500)):
        X = np.vstack([np.ones_like(T), T - T.mean(), np.sin(2 * np.pi * T / P), np.cos(2 * np.pi * T / P)]).T
        c, *_ = np.linalg.lstsq(X / e[:, None], y / e, rcond=None)
        chi = np.sum(((y - X @ c) / e) ** 2)
        if chi < best[0]: best = (chi, (P, np.hypot(c[2], c[3]), c))
    return best

rows = []
for f in glob.glob('etv/*.npz'):
    tic = int(os.path.basename(f)[:-4])
    d = np.load(f)
    r = {'tic': tic}
    for lab in ('p', 's'):
        if lab not in d: continue
        a = d[lab]; sec = d[lab + '_sec']
        k, T, sig, dep, sdep, c2, oc, good = a.T; good = good.astype(bool)
        if good.sum() < 10: continue
        g = binned(oc, sig, sec, good, k, T)
        if len(g) < 5: continue
        y = g.m.values * 1440; e = g.e.values * 1440; TT = g['T'].values
        X1 = np.vstack([np.ones_like(TT), TT - TT.mean()]).T
        c1, *_ = np.linalg.lstsq(X1 / e[:, None], y / e, rcond=None); chi_lin = np.sum(((y - X1 @ c1) / e) ** 2)
        X2 = np.vstack([np.ones_like(TT), TT - TT.mean(), (TT - TT.mean()) ** 2]).T
        c2_, *_ = np.linalg.lstsq(X2 / e[:, None], y / e, rcond=None); chi_q = np.sum(((y - X2 @ c2_) / e) ** 2)
        chi_s, (Ps, As, cs) = sinefit(TT, y, e)
        n = len(g)
        r.update({lab + '_nsec': n, lab + '_chi_lin': chi_lin / (n - 2), lab + '_chi_q': chi_q / (n - 3),
                  lab + '_chi_sin': chi_s / max(n - 5, 1), lab + '_Psin': Ps, lab + '_Asin_min': As,
                  lab + '_ptp_min': np.ptp(y - X1 @ c1), lab + '_mede_min': np.median(e),
                  lab + '_depth_cv': np.std(dep[good]) / np.median(dep[good])})
        r[lab + '_g'] = g
    rows.append(r)
R = pd.DataFrame(rows)
R = R.merge(cat[['Tmag', 'period', 'morph_coeff', 'ra', 'dec']], left_on='tic', right_index=True)
# significance: delta chi2 lin->sin per point, require residual ptp >> errors
R['score'] = (R.p_chi_lin * (R.p_nsec - 2) - R.p_chi_sin * (R.p_nsec - 5)).fillna(0)
R.drop(columns=[c for c in R.columns if c.endswith('_g')]).sort_values('score', ascending=False).to_csv('etv_ranked.csv', index=False)
os.makedirs('plots', exist_ok=True)
top = R.sort_values('score', ascending=False).head(60)
for _, r in top.iterrows():
    fig, ax = plt.subplots(2, 1, figsize=(9, 6), sharex=True)
    d = np.load(f'etv/{r.tic}.npz')
    for i, lab in enumerate(('p', 's')):
        if lab not in d: continue
        a = d[lab]; k, T, sig, dep, sdep, c2, oc, good = a.T; good = good.astype(bool)
        ax[0].errorbar(T[good], oc[good] * 1440, sig[good] * 1440, fmt='.', ms=2, alpha=0.3, color='C%d' % i)
        g = r.get(lab + '_g')
        if isinstance(g, pd.DataFrame):
            ax[0].errorbar(g['T'], g.m * 1440, g.e * 1440, fmt='o', color='C%d' % i, label=lab)
        ax[1].plot(T[good], dep[good], '.', ms=2, color='C%d' % i)
    ax[0].set_ylabel('O-C (min)'); ax[1].set_ylabel('depth scale'); ax[1].set_xlabel('BTJD')
    lo, hi = np.nanpercentile(np.concatenate([np.load(f'etv/{r.tic}.npz')[l][:, 6] * 1440 for l in ('p', 's') if l in d]), [2, 98])
    ax[0].set_ylim(lo - 2, hi + 2); ax[0].legend()
    ax[0].set_title(f'TIC {r.tic}  P={r.period:.4f} d  Tmag={r.Tmag:.1f} morph={r.morph_coeff:.2f}  score={r.score:.0f}')
    fig.savefig(f'plots/oc_{r.tic}.png', dpi=80); plt.close(fig)
print(R.drop(columns=[c for c in R.columns if c.endswith('_g')]).sort_values('score', ascending=False)[
    ['tic', 'period', 'Tmag', 'morph_coeff', 'p_nsec', 'p_chi_lin', 'p_chi_q', 'p_chi_sin', 'p_Psin', 'p_Asin_min', 'p_mede_min', 's_chi_lin', 's_Psin', 's_Asin_min', 'score']].head(60).to_string())
