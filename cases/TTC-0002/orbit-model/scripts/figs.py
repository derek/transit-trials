"""Figures for the case page: eclipse timing with the model and its two parts; what Gaia should see for different
amounts of light from the third star.  Output: ../figures/*.png"""
from common import *
import pandas as pd, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
import gaia as GA
FIG = os.path.join(HERE, '..', 'figures'); os.makedirs(FIG, exist_ok=True)
d = pd.read_csv(os.path.join(DATA, 'eclipse_times.csv')); yr = lambda t: 2014.0+(t+2457000-2456658.5)/365.25
fig, ax = plt.subplots(2, 1, figsize=(9, 6), sharex=True, gridspec_kw=dict(height_ratios=[3, 1]))
for kind, c in (('primary', 'C0'), ('secondary', 'C1')):
    w = d.kind == kind; ax[0].errorbar(yr(d.t_btjd[w]), d.oc_measured_min[w], d.err_min[w], fmt='o', ms=2.5, color=c, alpha=0.6, label=f'{kind} eclipses (measured)')
    ax[1].errorbar(yr(d.t_btjd[w]), d.resid_min[w], d.err_min[w], fmt='o', ms=2.5, color=c, alpha=0.6)
c = pd.read_csv(os.path.join(DATA, 'timing_model_curve.csv')); c = c[c.t_btjd < 4100]
ax[0].plot(yr(c.t_btjd), c.oc_model_min, 'k-', lw=1, label='three-star model')
ax[0].plot(yr(c.t_btjd), c.light_travel_part_min, '--', color='C2', lw=0.9, label='light-travel part')
ax[0].plot(yr(c.t_btjd), c.gravity_part_min, ':', color='C3', lw=1.1, label="third star's pull on the pair")
ax[0].set_ylabel('eclipse early (-) / late (+)\n(minutes)'); ax[0].legend(fontsize=7, ncol=2); ax[1].axhline(0, color='k', lw=0.5)
ax[1].set_ylabel('data - model\n(minutes)'); ax[1].set_xlabel('year')
ax[0].set_title('Metronome (TIC 55369219): eclipse times and the three-star model')
fig.tight_layout(); fig.savefig(os.path.join(FIG, 'metronome_timing_model.png'), dpi=130); plt.close(fig)
p = json.load(open(BEST)); bs = np.linspace(0, 0.35, 15); r = GA.predict(p, betas=tuple(bs))
fig, ax = plt.subplots(1, 2, figsize=(9, 3.6))
ax[0].plot(bs*100, [r[f'dr4_beta{b:.2f}']['loop_semimajor_mas'] for b in bs], 'k-')
ax[0].set_xlabel("third star's share of the light (%)"); ax[0].set_ylabel('size of the wobble Gaia DR4\nshould see (milliarcseconds)')
ax[1].plot(bs*100, [r[f'dr3_beta{b:.2f}']['jerk'] for b in bs], 'k-', label='model')
ax[1].axhspan(GA.OBS['jerk']-3*GA.OBS['jerk_err'], GA.OBS['jerk']+3*GA.OBS['jerk_err'], color='C1', alpha=0.4, label='Gaia DR3 measured')
ax[1].set_xlabel("third star's share of the light (%)"); ax[1].set_ylabel('change of curvature in Gaia DR3\n(mas per year cubed)'); ax[1].legend(fontsize=7)
for a in ax:
    a.axvspan(19, 37, color='C0', alpha=0.12)
ax[0].text(20, ax[0].get_ylim()[1]*0.9, 'total-brightness\nestimate', fontsize=7, color='C0')
fig.tight_layout(); fig.savefig(os.path.join(FIG, 'metronome_gaia_forecast.png'), dpi=130); plt.close(fig)
print('ok')
