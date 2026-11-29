"""Eclipse-timing figure per lead: how early or late each eclipse came (after a constant schedule), with the
delay Gaia DR3's orbit predicts drawn at the fitted size c and at c = 1. Writes figures/oc_<TIC>.png."""
import os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np, pandas as pd
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
import orbit
D = os.path.join(HERE, '..', 'data'); F = os.path.join(HERE, '..', 'figures'); os.makedirs(F, exist_ok=True)


def fig(tic, sub='timing', orbits='gaia_orbits.csv'):
    r = json.load(open(os.path.join(D, sub, f'{tic}.json')))
    if not r.get('gaia'): return None
    z = np.load(os.path.join(D, sub, f'{tic}.npz'))
    O = pd.read_csv(os.path.join(D, orbits)); O = O[O.source_id == r['source_id']]
    order = {'AstroSpectroSB1': 0, 'SB1': 1, 'Orbital': 2}
    o = sorted([x for _, x in O.iterrows() if x.nss_solution_type in order], key=lambda x: order[x.nss_solution_type])[0]
    pr = orbit.prediction(o); g = r['gaia'][0]
    sets = [(n, z[f'{n}_k'], z[f'{n}_T'], z[f'{n}_sT']) for n in ('main', 'second') if f'{n}_T' in z.files]
    T = np.concatenate([s[2] for s in sets]); sT = np.concatenate([s[3] for s in sets])
    k = np.concatenate([s[1] + (0.5 if i else 0) for i, s in enumerate(sets)])
    sec = np.concatenate([np.full(len(s[2]), i) for i, s in enumerate(sets)])
    cols = [(sec == 0).astype(float), k] + ([(sec == 1).astype(float)] if len(sets) > 1 else [])
    X = np.vstack(cols).T; dA = orbit.delay(T, pr) / 86400
    X1 = np.column_stack([X, dA]); w = 1 / sT
    c1, *_ = np.linalg.lstsq(X1 * w[:, None], T * w, rcond=None)
    oc = (T - X @ c1[:-1]) * 1440                     # minutes, the Gaia part left in
    tt = np.linspace(T.min() - 30, T.max() + 30, 2000)
    fig_, ax = plt.subplots(figsize=(8, 4))
    for i, (n, *_r) in enumerate(sets):
        m = sec == i
        ax.errorbar(T[m], oc[m], yerr=sT[m] * 1440, fmt='o', ms=2.5, alpha=0.35, color=('C0', 'C1')[i], label=('deeper eclipse', 'shallower eclipse')[i])
    # sector averages
    for i in range(len(sets)):
        m = sec == i
        grp = np.round(T[m] / 13.7)
        for gk in np.unique(grp):
            q = m.copy(); q[m] = grp == gk
            ww = 1 / sT[q] ** 2
            ax.plot(np.average(T[q], weights=ww), np.average(oc[q], weights=ww), 's', ms=7, mec='k', color=('C0', 'C1')[i])
    ax.plot(tt, c1[-1] * orbit.delay(tt, pr) / 60, 'k-', lw=1.2, label=f"Gaia DR3 orbit, fitted size c = {g['c']:.2f}")
    ax.plot(tt, orbit.delay(tt, pr) / 60, 'k:', lw=1, label='Gaia DR3 orbit, c = 1 (pair = the star Gaia sees)')
    ax.set_xlabel('time (BTJD = BJD - 2457000)'); ax.set_ylabel('eclipse early (-) / late (+), minutes')
    ax.set_title(f"TIC {tic}: eclipse timing against Gaia's {pr['P']:.0f}-day orbit ({pr['type']})", fontsize=10)
    ax.legend(fontsize=7, loc='best'); fig_.tight_layout()
    p = os.path.join(F, f'oc_{tic}.png'); fig_.savefig(p, dpi=110); plt.close(fig_)
    return p


if __name__ == '__main__':
    for tic in pd.read_csv(os.path.join(D, 'leads.csv')).tic:
        try:
            print(tic, fig(int(tic)))
        except FileNotFoundError as e:
            print(tic, 'skip', e)
