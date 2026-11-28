import pickle, numpy as np, pandas as pd, sys
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
sys.path.insert(0,'scripts'); from config import CFG
for tic in [300560295, 167208380, 55369219, 167304040]:
    R = pickle.load(open(f'out/real_{tic}.pkl', 'rb')); I = pd.read_csv(f'out/inj_{tic}.csv', keep_default_na=False)
    band = I[I.test == 'null'].ptp.astype(float).max() / 2
    fig, ax = plt.subplots(2, 1, figsize=(9, 6.5), sharex=True, gridspec_kw=dict(height_ratios=[2, 1]))
    for df, col, lab in zip(R['dfs'], ['C0', 'C1'], ['primary eclipse', 'secondary eclipse']):
        d = df[df.good]; X = np.vstack([np.ones(len(d)), d['T'] - d['T'].mean()]).T
        y = d.oc.values * 1440; c, *_ = np.linalg.lstsq(X, y, rcond=None)
        ax[0].errorbar(d['T'], y - X @ c, d.eT * 1440, fmt='o', ms=3, color=col, label=lab)
        ax[1].plot(d['T'], d.dep, 'o', ms=3, color=col)
    ax[0].axhspan(-band, band, color='0.5', alpha=0.35, label=f'biggest fake wobble from this star\'s own noise and spots (±{band:.1f} min)')
    ax[0].set_ylabel('eclipse early(-)/late(+) [min]'); ax[0].legend(fontsize=7); ax[0].set_title(CFG[tic]['name'] + ': eclipse timing, re-measured 2026-11-26')
    ax[1].set_ylabel('eclipse depth\n(relative)'); ax[1].set_xlabel('TESS time (BTJD); 1500≈2019.4, 2500≈2022.1, 3500≈2024.8, 4000≈2026.2')
    fig.tight_layout(); fig.savefig(f'fig/TIC{tic}_etv_retest.png', dpi=100); plt.close(fig)
