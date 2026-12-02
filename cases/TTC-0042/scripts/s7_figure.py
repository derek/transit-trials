"""Figure: eclipse times minus a steady schedule for TIC 271924412, with the outer-orbit model fixed to
Gaia DR4's period, shape and timing (data/dynamical_fit.json).  -> figures/oc_271924412.png"""
import os, json, numpy as np
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt, matplotlib.ticker
C = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
d = json.load(open(os.path.join(C, 'data/dynamical_fit.json')))
T = np.array(d['oc']['T']); sec = np.array(d['oc']['sec']); e = np.array(d['oc']['sT_min'])
oc = np.array(d['figure']['oc_vs_model_line_min'])
tt = np.array(d['figure']['t']); mod = np.array(d['figure']['model_min']); lt = np.array(d['figure']['ltte_expected_min'])
groups = [(1500, 1560), (2220, 2290), (2955, 2995), (3685, 3725), (4340, 4375)]
fig, axs = plt.subplots(1, len(groups), figsize=(12, 4.2), sharey=True, gridspec_kw=dict(wspace=0.06))
for ax, (a, b) in zip(axs, groups):
    m = (tt > a) & (tt < b)
    ax.plot(tt[m], mod[m], color='0.25', lw=1.6, label='Gaia DR4 orbit: light delay + pull of the third star (sizes fitted)')
    ax.plot(tt[m], lt[m], color='0.55', lw=1.2, ls=':', label='Gaia DR4 orbit: light delay alone (size from Gaia\'s masses)')
    for s, col, lab in ((0, '#1f77b4', 'shallower eclipse (2.2%)'), (1, '#ff7f0e', 'deeper eclipse (2.9%)')):
        k = (sec == s) & (T > a) & (T < b)
        ax.errorbar(T[k], oc[k], e[k], fmt='o', ms=4, color=col, label=lab)
    ax.set_xlim(a, b); ax.grid(alpha=0.3); ax.xaxis.set_major_locator(matplotlib.ticker.MaxNLocator(3))
    yr = 2000 + (np.mean([a, b]) + 2457000 - 2451545) / 365.25
    ax.set_title(f'{int(yr)}', fontsize=10)
    ax.set_xlabel('BTJD (days)', fontsize=9); ax.tick_params(labelsize=8)
axs[0].set_ylabel('eclipse early (-) or late (+), minutes')
h, l = axs[1].get_legend_handles_labels()
fig.legend(h, l, loc='lower center', ncol=2, fontsize=8, frameon=False)
fig.suptitle('TIC 271924412: eclipse timing against Gaia DR4\'s 112.9-day orbit', fontsize=11)
fig.subplots_adjust(bottom=0.27, top=0.86, left=0.07, right=0.99)
os.makedirs(os.path.join(C, 'figures'), exist_ok=True)
fig.savefig(os.path.join(C, 'figures/oc_271924412.png'), dpi=110)
