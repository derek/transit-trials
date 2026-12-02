import json, numpy as np, sys, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
sys.argv=[sys.argv[0],'searches/TTS-0138/timing/data/times.json']+sys.argv[1:]
import ttvgrid as g
yr = lambda btjd: 2019.0 + (np.asarray(btjd) - 1484.5) / 365.25   # BTJD 1484.5 = 1 Jan 2019
which, out = sys.argv[2], sys.argv[4]
d = json.load(open(f'searches/TTS-0157/data/pred_{which}_0.94.json')); S = d['solutions']
ep, tc, er = g.load('all_six')
T0, P = 1703.472778806406, 29.87136090597421
fams = [('inside, near 2:1 (13-17 d)', 13, 17, '#1f77b4'), ('outside, near 4:3 (38-41 d)', 38, 41, '#2ca02c'), ('outside, near 2:1 (53-61 d)', 53, 61, '#d62728'), ('outside, 80-400 d', 80, 401, '#9467bd')]
fig, ax = plt.subplots(figsize=(10, 5.2), dpi=130)
for name, lo, hi, col in fams:
    k = [s for s in S if lo <= s['Pc'] < hi][:15]
    for i, s in enumerate(k):
        b = np.array(s['b_all']); n = np.arange(len(b)); x = T0 + P * n
        ax.plot(yr(x), (b - x) * 24, color=col, alpha=0.35, lw=1, label=name if i == 0 else None)
ax.errorbar(yr(tc), (tc - (T0 + P * ep)) * 24, yerr=er * 24, fmt='o', color='k', ms=6, zorder=5, label='measured TESS dips')
for sec, st in [(120, 4561.), (126, 4724.), (127, 4751.)]:
    ax.axvspan(yr(st), yr(st + 27), color='orange', alpha=0.25)
    
ax.set_ylim(-8, 8); ax.text(yr(4650), -7.5, 'TESS returns\n(Sectors 120, 126-127,\ndates approximate)', ha='center', fontsize=8, color='#a65e00')
ax.set_xlabel('year'); ax.set_ylabel('dip arrives late (+) or early (-), hours')
ax.set_title('Stutter (TOI-1434.01): measured dip times and companions that fit them')
ax.legend(fontsize=8, loc='lower left'); fig.tight_layout(); fig.savefig(out)
