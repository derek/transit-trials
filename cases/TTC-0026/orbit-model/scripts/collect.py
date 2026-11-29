"""Step 10: every number quoted on the case page and in the forecasts, recomputed from the raw outputs
(data/fit_full.json, posterior_full.csv, gaia_forecast.json, holdout.json, shape.json) into data/headline.json.
Usage: collect.py waltz|beacon"""
from common import *
import pandas as pd
import ltte as L

s = star(sys.argv[1])
F = json.load(open(os.path.join(s['data'], 'fit_full.json')))
Q = pd.read_csv(os.path.join(s['data'], 'posterior_full.csv'))
GF = json.load(open(os.path.join(s['data'], 'gaia_forecast.json')))
H = json.load(open(os.path.join(s['data'], 'holdout.json')))
SH = json.load(open(os.path.join(s['data'], 'shape.json')))
AU_MIN = 1.495978707e8 / 299792.458 / 60; AUD = 1731.45683
e = Q['sqecw'] ** 2 + Q['sqesw'] ** 2; w = np.arctan2(Q['sqesw'], Q['sqecw'])
a12sini = Q['A'] / AU_MIN; fm = a12sini ** 3 / (Q['P2'] / 365.25) ** 2
lo, hi = GF['pair_mass_range']
def m3min(M12):
    m = np.full(len(fm), 0.5)
    for _ in range(80): m = (fm * (M12 + m) ** 2) ** (1 / 3)
    return m
def q(x, p=(2.5, 50, 97.5)): return [float(v) for v in np.percentile(x, p)]
def date(btjd): return str(pd.Timestamp('2014-12-08T12:00:00') + pd.to_timedelta(float(btjd), unit='D'))[:10]
tp = Q['tp'].values; P2 = Q['P2'].values
# close passes (periastron) from 2014 to 2034
passes = []
for k in range(-4, 5):
    t = tp + k * P2; m = np.median(t)
    if -100 < m < 7400: passes.append(dict(median=date(m), range95=[date(np.percentile(t, 2.5)), date(np.percentile(t, 97.5))]))
K = 2 * np.pi * a12sini / (Q['P2'] * np.sqrt(1 - e ** 2)) * AUD
plx = GF['dr3']['plx']
m3_med = float(np.median(m3min(np.mean(GF['pair_mass_range']))))
q3 = m3_med / (np.mean(GF['pair_mass_range']) + m3_med)   # third star's share of the mass (edge-on minimum), for the pull estimate
out = dict(star=s['name'], tic=s['tic'], n_eclipses=F['n'], n_main=F['n_main'], n_second=F['n_second'],
           years=[round(2014 + (F['t_first'] + 2457000 - 2456658.5) / 365.25, 2), round(2014 + (F['t_last'] + 2457000 - 2456658.5) / 365.25, 2)],
           P2_days=q(Q['P2']), P2_years=q(Q['P2'] / 365.25), e=q(e), w_pair_deg=q(np.degrees(w) % 360), A_min=q(Q['A']), a12sini_AU=q(a12sini),
           fm_Msun=q(fm), m3_min_Msun_low_pair=q(m3min(lo)), m3_min_Msun_high_pair=q(m3min(hi)), pair_mass_range=[lo, hi],
           jitter_min=F['post']['jitter_min'], chi2=F['chi2'], dof=F['dof'], chi2_straight=F['chi2_straight'], chi2_parabola=F['chi2_parabola'],
           close_passes=passes, K_pair_kms=q(K),
           alpha_sini_mas_if_dark=q(a12sini * plx), parallax_mas=plx,
           dr4_window_orbits=float((2458869.42 - 2456863.94) / np.median(Q['P2'])),
           mass_ratio_for_pull=q3,
           dynamical_delay_amplitude_min=float(1 / (2 * np.pi) * q3 * F['best']['P'] ** 2 / np.median(Q['P2']) * (1 - np.median(e) ** 2) ** -1.5 * L.DAY),
           holdout=dict((k, H[k]) for k in ('cut_btjd', 'n_fit', 'n_forecast', 'fraction_inside_95', 'sectors_inside', 'rms_forecast_minus_observed_min',
                                            'holdout_P2_days', 'full_P2_days')),
           shape=dict((k, SH[k]) for k in ('rs', 'k', 'incl_deg', 'J', 'L3')),
           gaia=dict((c, dict(mean_match=GF['cases'][c]['allowance_15pct']['mean_match'],
                              alpha_mas=GF['cases'][c]['allowance_15pct']['alpha_mas'], inclination_deg=GF['cases'][c]['allowance_15pct']['inclination_deg'],
                              m3_Msun=GF['cases'][c]['allowance_15pct']['m3_Msun'], beta=GF['cases'][c]['allowance_15pct']['beta'],
                              before_dr3_alpha_mas=GF['cases'][c]['before_dr3']['alpha_mas'], before_dr3_m3_Msun=GF['cases'][c]['before_dr3']['m3_Msun']))
                     for c in GF['cases']),
           note='[2.5, 50, 97.5] percentiles of the sampled timing fit unless named otherwise; dynamical delay (the direct pull of the third star, analytic estimate) for its minimum mass and the middle of the pair-mass range')
dump(out, os.path.join(s['data'], 'headline.json'))
print(json.dumps(out, indent=1, default=float)[:6000])
