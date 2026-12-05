"""Three figures for the case page. Needs the DIPLO venv (lccache, bh_gb5) and the along-scan points (s01_load.py output).
usage: python s06_figures.py <passes_noexs.npz> <out dir>"""
import sys, json, numpy as np
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from astropy.timeseries import LombScargle
sys.path.insert(0, '/home/user/transit-trials/ops/gaia-dr4/scripts')
import bh_gb5 as G, lccache as lc, pandas as pd
d = dict(np.load(sys.argv[1])); out = sys.argv[2]
plt.rcParams.update({'font.size': 10, 'axes.spines.top': False, 'axes.spines.right': False})
# 1 TESS
L = lc.lightcurve(71670626, 'tess-spoc'); t = np.asarray(L['time']); f = np.asarray(L['pdcsap_flux'], float); q = np.asarray(L['quality']); s = np.asarray(L['sector'])
fig, ax = plt.subplots(2, 1, figsize=(8, 5.2), gridspec_kw=dict(height_ratios=[1.1, 1]))
for sec, c in zip((62, 63), ('#1f77b4', '#d62728')):
    m = (s == sec) & (q == 0) & np.isfinite(f); tt, ff = t[m], f[m] / np.nanmedian(f[m])
    nb = int((tt.max() - tt.min()) * 24 / 2); bins = np.linspace(tt.min(), tt.max(), nb + 1); idx = np.digitize(tt, bins)
    bt = np.array([tt[idx == i].mean() for i in range(1, nb + 1) if (idx == i).sum() > 5]); bf = np.array([ff[idx == i].mean() for i in range(1, nb + 1) if (idx == i).sum() > 5])
    ax[0].plot(bt, (bf - 1) * 100, '.', ms=3, color=c, label=f'sector {sec}')
ax[0].set_ylabel('brightness change (%)'); ax[0].set_xlabel('time (TESS days)'); ax[0].legend(frameon=False, loc='upper right'); ax[0].set_title('TESS: a quiet star, no dips (NASA 2-minute data, 2-hour averages)', loc='left')
fr = np.linspace(1 / 20, 1 / 0.5, 5000)
for sec in (9, 36, 62, 63):
    m = (s == sec) & (q == 0) & np.isfinite(f)
    if m.sum() < 500: continue
    tt, ff = t[m], f[m] / np.nanmedian(f[m]); p = LombScargle(tt, ff).power(fr); ax[1].plot(1 / fr, p, lw=1, label=f'sector {sec}')
ax[1].axvline(17.434 / 2, color='k', ls=':', lw=1); ax[1].text(17.434 / 2 + 0.2, ax[1].get_ylim()[1] * 0.9, 'half the 17.4 d orbit', fontsize=8)
ax[1].set_xscale('log'); ax[1].set_xlabel('period (days)'); ax[1].set_ylabel('periodogram power'); ax[1].legend(frameon=False, ncol=4, fontsize=8)
ax[1].set_title('Slow repeating pattern at 8-9 days in three of four sectors (starspots or the pair, not separated)', loc='left', fontsize=9)
fig.tight_layout(); fig.savefig(out + '/tess.png', dpi=150); plt.close(fig)
# 2 Gaia orbit fit
fit = json.load(open(sys.argv[1].replace('passes_noexs.npz', 'fit3.json'))) if False else json.load(open('/home/user/transit-trials/searches/TTS-0189/data/fit3.json'))
t_ref = float(np.mean(d['t'])); o, i = fit['outer'], fit['inner']
M = G.design(d, o[0], o[1], o[2], t_ref); M2 = G.design(d, i[0], i[1], i[2], t_ref)[:, 5:]; MM = np.hstack([M, M2]); beta = np.array(fit['beta'])
astro = M[:, :5] @ beta[:5]; outer = M[:, 5:9] @ beta[5:9]; inner = M2 @ beta[9:13]
y = d['w'] - astro
yr = 2010.0 + d['t'] / 365.25
fig, ax = plt.subplots(3, 1, figsize=(8, 7), sharex=True)
ax[0].plot(yr, y, 'k.', ms=4, label='Gaia along-scan position (motion and parallax removed)'); ax[0].plot(yr, outer + inner, 'r.', ms=3, label='both orbits (our fit)'); ax[0].legend(frameon=False, fontsize=8, loc='upper left'); ax[0].set_ylabel('mas')
ax[0].set_title('Gaia DR4 positions, one point per pass: the 505-day swing is the big wave', loc='left', fontsize=9)
ax[1].plot(yr, y - outer, 'k.', ms=4); ax[1].plot(yr, inner, 'r.', ms=3); ax[1].set_ylabel('mas'); ax[1].set_title('After removing the 505-day orbit: the 17.4-day pair shows as the small, fast wiggle', loc='left', fontsize=9)
ax[2].plot(yr, y - outer - inner, 'k.', ms=4); ax[2].axhline(0, color='grey', lw=.5); ax[2].set_ylabel('mas'); ax[2].set_xlabel('year'); ax[2].set_title('Left over: 0.09 mas rms, about 3 times the quoted errors, no further orbit found', loc='left', fontsize=9)
fig.tight_layout(); fig.savefig(out + '/gaia_orbits.png', dpi=150); plt.close(fig)
# 3 sky layout
P = pd.read_csv('/home/user/transit-trials/searches/TTS-0189/data/dr4/group2.csv'); a = pd.read_csv('/home/user/transit-trials/searches/TTS-0189/data/dr4/dr4_all_source_astrometry.csv').iloc[0]
nb_ra, nb_dec = 156.27497699081383, -32.762761699587045
def off(ra, dec): return (ra - a.ra) * np.cos(np.radians(a.dec)) * 3600, (dec - a.dec) * 3600
fig, ax = plt.subplots(1, 2, figsize=(9, 4.4))
ax[0].plot(0, 0, 'o', ms=14, color='#e8a33d'); ax[0].annotate('stars 1 + 2 (17.4 d pair)\n+ star 3 (505 d)', (0, 0), (0.25, -0.5), fontsize=8)
x, y_ = off(nb_ra, nb_dec); ax[0].plot(x, y_, 'o', ms=7, color='#c0504d'); ax[0].annotate('star 4: red dwarf, 1.9 arcsec (109 AU)', (x, y_), (x - 1.9, y_ + 0.25), fontsize=8)
ax[0].set_xlim(-2.5, 2.5); ax[0].set_ylim(-1.5, 2.8); ax[0].set_aspect('equal'); ax[0].set_xlabel('arcsec east'); ax[0].set_ylabel('arcsec north'); ax[0].set_title('Group 1 (zoomed)', loc='left')
ax[1].plot(0, 0, 'o', ms=8, color='#e8a33d', label='group 1 (4 stars)')
for _, r in P.iterrows():
    x, y_ = off(r.ra, r.dec); ax[1].plot(x, y_, 'o', ms=5, color='#4f81bd')
ax[1].plot([], [], 'o', ms=5, color='#4f81bd', label='group 2 (two red dwarfs 0.43 arcsec apart;\none has a 477-day orbit)')
ax[1].legend(frameon=False, fontsize=8, loc='lower left'); ax[1].set_xlim(-30, 100); ax[1].set_ylim(-30, 100); ax[1].set_aspect('equal'); ax[1].set_xlabel('arcsec east'); ax[1].set_title('Group 2 is 114 arcsec away (6,480 AU)', loc='left')
fig.tight_layout(); fig.savefig(out + '/layout.png', dpi=150); plt.close(fig)
print('ok')
