import pickle, numpy as np, pandas as pd, sys
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
sys.path.insert(0,'scripts'); from config import CFG; from etv2 import ltte
fig, axs = plt.subplots(4, 1, figsize=(9, 12))
for ax, tic in zip(axs, [300560295, 167208380, 55369219, 167304040]):
    R = pickle.load(open(f'out/real_{tic}.pkl', 'rb')); I = pd.read_csv(f'out/inj_{tic}.csv', keep_default_na=False)
    nul = I[(I.test == 'null') & (I.status == 'ok')]; band = nul.ptp.max() / 2
    for df, col, lab in zip(R['dfs'], ['C0', 'C1'], ['primary eclipse', 'secondary eclipse']):
        d = df[df.good]; X = np.vstack([np.ones(len(d)), d['T'] - d['T'].mean()]).T
        y = d.oc.values * 1440; c, *_ = np.linalg.lstsq(X, y, rcond=None)
        ax.errorbar(d['T'], y - X @ c, d.eT * 1440, fmt='o', ms=3, color=col, label=lab)
    ax.axhspan(-band, band, color='0.5', alpha=0.35, label=f'largest wobble from noise/spots alone (±{band:.1f} min)')
    ax.set_ylabel('eclipse early(-)/late(+) [min]'); ax.set_title(CFG[tic]['name']); ax.legend(fontsize=7, loc='best')
axs[-1].set_xlabel('TESS time (BTJD); 1500≈2019.4, 2500≈2022.1, 3500≈2024.8, 4000≈2026.2')
fig.tight_layout(); fig.savefig('fig/etv_vs_noise.png', dpi=100)
