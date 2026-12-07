"""Figures for TTC-0045 from the files saved by search TTS-0229. No network.
Run from the repo root: python3 cases/TTC-0045/scripts/make_figures.py"""
import json, os
import numpy as np, pandas as pd
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LEAD = os.path.join(HERE, '..', '..', 'searches', 'TTS-0229', 'data', 'lead_144818726')
shape = json.load(open(os.path.join(LEAD, 'shape_144818726.json')))
pred = json.load(open(os.path.join(LEAD, 'predict_144818726.json')))
tc, P = shape['tc_btjd'], pred['period_d']
half = shape['t14_h'] / 2

tess = pd.read_csv(os.path.join(LEAD, 'tess_dip_lightcurve.csv'))
gaia = pd.read_csv(os.path.join(LEAD, 'gaia_epoch_photometry_144818726.csv'))

# 1. the TESS dip
fig, ax = plt.subplots(figsize=(8, 4.2), dpi=130)
h = (tess.btjd - tc) * 24
ax.plot(h, (tess.flux - 1) * 100, '.', color='#3b6ea5', ms=5)
ax.axhline(0, color='0.6', lw=0.8)
ax.axhline(-shape['depth'] * 100, color='#c0504d', lw=0.8, ls=':')
ax.axvspan(-half, half, color='0.92', zorder=0)
ax.set_xlim(-30, 30)
ax.set_xlabel('Hours from mid-dip (1 March 2021, BTJD %.3f)' % tc)
ax.set_ylabel('Change in brightness (%)')
ax.set_title('TIC 144818726: the one dip TESS saw (sector 36, 10-minute data)')
fig.tight_layout(); fig.savefig(os.path.join(HERE, 'figures', 'tess_dip.png')); plt.close(fig)

# 2. Gaia's readings, by date and folded on the 75.81-day rhythm
fig, (a, b) = plt.subplots(1, 2, figsize=(10, 4.2), dpi=130, sharey=True)
low = gaia.g_ppt < -5
a.plot(gaia.btjd[~low], gaia.g_ppt[~low] / 10, 'o', color='0.45', ms=4)
a.plot(gaia.btjd[low], gaia.g_ppt[low] / 10, 'o', color='#c0504d', ms=6)
a.axhline(0, color='0.6', lw=0.8)
a.set_xlabel('Date (BTJD)'); a.set_ylabel('Change in brightness, Gaia G (%)')
a.set_title('Gaia: %d readings over 5.5 years' % len(gaia))
ph = ((gaia.btjd - tc + P / 2) % P - P / 2) * 24
b.plot(ph[~low], gaia.g_ppt[~low] / 10, 'o', color='0.45', ms=4, label='Gaia reading')
b.plot(ph[low], gaia.g_ppt[low] / 10, 'o', color='#c0504d', ms=6, label='Gaia, 5 Sept 2017')
th = (tess.btjd - tc) * 24
b.plot(th, (tess.flux - 1) * 100, '.', color='#3b6ea5', ms=3, alpha=0.6, label='TESS, 1 March 2021')
b.axvspan(-half, half, color='0.92', zorder=0)
b.axhline(0, color='0.6', lw=0.8)
b.set_xlim(-30, 30)
b.set_xlabel('Hours from mid-dip, every %.3f days' % P)
b.set_title('The same readings lined up on the 75.81-day rhythm')
b.legend(fontsize=8, loc='lower right')
fig.tight_layout(); fig.savefig(os.path.join(HERE, 'figures', 'gaia_dip.png')); plt.close(fig)
print('low Gaia points:', int(low.sum()), 'of', len(gaia), '; hours from mid-dip:', np.round(ph[low].values, 2))
