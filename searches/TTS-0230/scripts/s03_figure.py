"""Figure: Gaia DR4 speeds folded on the TESS rhythm with the fitted wave, and the blind speed-only period search."""
import json, numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt, pyarrow.parquet as pq
import importlib.util
D = 'searches/TTS-0230/data/'; R = json.load(open(D + 'rv_result.json'))
d = pq.read_table(D + 'gaia_dr4_epoch_rv_2931066178799941888.parquet').to_pandas()
ok = d.rv_validity_flag & (d.outlier_status == 0) & d.radial_velocity.notna()
t = d.obs_time_rv[ok].to_numpy() + 2455197.5 - 2457000.0; v = d.radial_velocity[ok].to_numpy(); e = d.radial_velocity_error[ok].to_numpy()
P, T0, K, g, ph = R['tess_P'], R['tess_T0'], R['K_kms'], R['gamma_kms'], R['phase_offset_orbits']
x = ((t - T0)/P + 0.25) % 1 - 0.25
fig, ax = plt.subplots(1, 2, figsize=(12, 4.4))
ee = np.sqrt(e**2 + R['jitter_kms']**2)
ax[0].errorbar(x, v, ee, fmt='o', ms=4, color='#2f4a63', ecolor='#9cb0c4', lw=1, label='Gaia DR4 speeds (error incl. %.0f km/s extra scatter)' % R['jitter_kms'])
xx = np.linspace(-0.25, 0.75, 400); ax[0].plot(xx, g + K*np.sin(2*np.pi*xx - 2*np.pi*ph), color='#c93a1c', lw=2, label='fit: swing ±%.1f km/s' % K)
for m in (0, 0.5): ax[0].axvline(m, color='k', ls=':', lw=1)
ax[0].text(0.01, ax[0].get_ylim()[1]*0.95 if ax[0].get_ylim()[1] > 0 else 0, 'TESS mid-dip', fontsize=9)
ax[0].axhline(g, color='grey', lw=0.8)
ax[0].set_xlabel('orbit phase on the TESS rhythm (0 = mid-dip)'); ax[0].set_ylabel('speed toward(-)/away(+) from us, km/s'); ax[0].legend(fontsize=8, loc='lower left')
ax[0].set_title('TIC 99146025: Gaia speeds folded on 3.01534 d')
z = np.load('/tmp/rv/_plot.npz'); ax[1].plot(1/z['freqs'], z['pw'], lw=0.6, color='#2f4a63'); ax[1].set_xscale('log')
ax[1].axvline(P, color='#c93a1c', ls='--', lw=1); ax[1].text(P*1.05, 0.9*z['pw'].max(), 'TESS 3.015 d', color='#c93a1c', fontsize=9)
ax[1].axhline(R['scrambled_p999'], color='grey', ls=':', lw=1); ax[1].text(0.32, R['scrambled_p999']+0.02, 'scrambled speeds: 1-in-1,000 level', fontsize=8, color='grey')
ax[1].set_xlabel('period searched (days), speeds only, no TESS input'); ax[1].set_ylabel('share of scatter explained'); ax[1].set_title('Blind search of the speeds: strongest at %.4f d' % R['blind_best_P'])
plt.tight_layout(); plt.savefig('searches/TTS-0230/figure.png', dpi=110); print('ok')
