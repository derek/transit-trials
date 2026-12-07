"""Figure: eclipse timing (observed minus predicted, minutes) for every eclipse, SPOC S14-55 and QLP S81."""
import json, numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
ev = json.load(open('data/eclipse_times.json')); T = json.load(open('data/timing.json')); Q = json.load(open('data/sector81_qlp.json'))
n = np.array([e['n'] for e in ev]); t = np.array([e['t'] for e in ev]); s = np.array([e['sig'] for e in ev])
oc = (t - (T['T0_btjd'] + n * T['P'])) * 1440; yr = 2014 + (t + 2457000 - 2456658.5) / 365.25
fig, ax = plt.subplots(figsize=(8, 3.6), dpi=150)
ax.errorbar(yr, oc, s * 1440, fmt='o', ms=4, color='#2b6cb0', label='TESS-SPOC, sectors 14, 41, 54, 55')
nq = np.array([r['n'] for r in Q['events']]); tq = T['T0_btjd'] + nq * T['P']
ax.errorbar(2014 + (tq + 2457000 - 2456658.5) / 365.25, [r['oc_min'] for r in Q['events']], [r['err_min'] for r in Q['events']], fmt='s', ms=4, color='#c05621', label='QLP, sector 81 (check)')
ax.axhline(0, color='k', lw=0.8); ax.set_ylim(-4, 4)
ax.set_xlabel('year'); ax.set_ylabel('eclipse early (-) or late (+), minutes')
ax.set_title('TIC 244352837 (C-0008): eclipses every %.5f days stay on time over 5 years' % T['P'], fontsize=10)
ax.legend(fontsize=8, loc='upper left'); fig.tight_layout(); fig.savefig('figures/eclipse_timing.png')
