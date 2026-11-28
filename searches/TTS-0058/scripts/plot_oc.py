import sys, numpy as np, pandas as pd, os
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
os.makedirs('/root/work2/plots', exist_ok=True)
S = pd.read_csv('/root/work2/etv_summary.csv').set_index('tic')
for tic in map(int, sys.argv[1:]):
    z = np.load(f'/root/work2/etv/{tic}.npz'); r = S.loc[tic]
    fig, ax = plt.subplots(2, 1, figsize=(9, 6), sharex=True)
    for i, lab in enumerate(('p', 's')):
        if lab not in z: continue
        a = z[lab]; g = a[:, 7].astype(bool)
        ax[0].errorbar(a[g, 1], a[g, 6] * 1440, a[g, 2] * 1440, fmt='.', ms=2, alpha=0.25, color=f'C{i}')
        b = z[lab + '_bin']; ax[0].errorbar(b[:, 1], b[:, 2] * 1440, b[:, 3] * 1440, fmt='o', color=f'C{i}', label={'p':'deeper eclipse','s':'shallower eclipse'}[lab])
        ax[1].plot(a[g, 1], a[g, 3], '.', ms=2, color=f'C{i}')
    ax[0].set_ylabel('eclipse early(-)/late(+) [min]'); ax[1].set_ylabel('depth scale'); ax[1].set_xlabel('time [BTJD]')
    ax[0].legend(); ax[0].set_title(f'TIC {tic}  P={r.P_used:.5f} d  ({r.pc_decision})')
    lo, hi = np.nanpercentile(z['p'][:, 6] * 1440, [1, 99]); pad = max(1, 0.3 * (hi - lo)); ax[0].set_ylim(lo - pad, hi + pad)
    fig.tight_layout(); fig.savefig(f'/root/work2/plots/oc_{tic}.png', dpi=80); plt.close(fig)
