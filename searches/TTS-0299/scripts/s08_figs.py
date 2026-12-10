import json, numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
r = json.load(open('../data/results.json')); j = r['joint']['slow']
E = np.array([3000, 5477.2256, 10000, 17320.508, 30000, 54772.256, 100000.0]); mid = np.sqrt(E[:-1] * E[1:])
fig, ax = plt.subplots(1, 2, figsize=(11, 4.2))
for nm, c in (('fast', 'C0'), ('slow', 'C1')):
    N = np.array(r['counts'][nm]); ax[0].plot(mid, N / N[:3].sum(), 'o-', color=c, label=f'{nm} stars (counts / counts in the 3 inner bins)')
ax[0].set_xscale('log'); ax[0].set_yscale('log'); ax[0].set_xlabel('projected separation (AU)'); ax[0].set_ylabel('pairs, scaled'); ax[0].legend(fontsize=8)
ax[0].set_title('Same finder, same bins: different shapes')
for nm, c in (('fast', 'C0'), ('slow', 'C1')):
    N = np.array(r['counts'][nm]); mu = np.array(j['init']['mu_' + nm]); mu2 = np.array(j['dm']['mu_' + nm])
    ax[1].plot(mid, (N - mu) / np.sqrt(mu), 's--', color=c, label=f'{nm}: shared broken slope')
    ax[1].plot(mid, (N - mu2) / np.sqrt(mu2), 'x:', color=c, label=f'{nm}: one slope + dark objects')
ax[1].axhline(0, color='k', lw=.5); ax[1].set_xscale('log'); ax[1].set_xlabel('projected separation (AU)'); ax[1].set_ylabel('misfit (sigma)'); ax[1].legend(fontsize=7)
ax[1].set_title('Joint fits: neither fits both samples'); fig.tight_layout(); fig.savefig('../data/shapes.png', dpi=130)
