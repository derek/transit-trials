"""TTS-0163 step 2: turn the DR4 rows from s01 into the numbers each forecast names. No judging here; the
Status lines in docs/gaia_dr4_predictions.md quote these numbers.
- Orbits: period, eccentricity, loop (semi_major_axis, mas), tilt, with errors; closest-pass dates
  (t_periastron counts from J2017.5 = JD 2457936.875, as in cases/TTC-0006/gaia_dr4/REPORT.md), shifted by whole
  periods to every pass inside 2014-2020.
- Planet candidates: DR4 publishes no dated speeds for them (DataLink has no epoch-velocity retrieval type; only
  RVS epoch spectra), so the speed test uses the summary scatter like cases/TTC-0039/gaia_dr4/kcap.py: the
  smallest sine-wave swing K that 95% of simulated speed sets (same count, span and noise, random times and phase)
  would push above the observed scatter. Run twice, with the published mean error as the noise and with no noise
  (the stricter cap), at the dip's period and twice it. All extra scatter is blamed on the swing, so the cap is an
  upper limit; when the cap is above the forecast's line the speeds cannot tell (without dates, extra scatter cannot
  be tied to a period), and the swing is not measured. None = above 60 km/s.
Usage: python3 s02_measure.py DATADIR"""
import sys, json, datetime as dt
import numpy as np, pandas as pd

D = sys.argv[1]
idmap = json.load(open(f'{D}/idmap.json'))
idmap['Mask']['dr4'] = [4769649280577737728]  # same id; see README (offset = proper motion, no propagation)
orb = pd.concat([pd.read_csv(f'{D}/nss_two_body_orbit.csv'), pd.read_csv(f'{D}/mask_nss_two_body_orbit.csv')])
acc = pd.concat([pd.read_csv(f'{D}/nss_acceleration_astro.csv'), pd.read_csv(f'{D}/mask_nss_acceleration_astro.csv')])
ast = pd.concat([pd.read_csv(f'{D}/all_source_astrometry.csv'), pd.read_csv(f'{D}/mask_all_source_astrometry.csv')])
rvs = pd.concat([pd.read_csv(f'{D}/all_source_rvs.csv'), pd.read_csv(f'{D}/mask_all_source_rvs.csv')])
nl = pd.read_csv(f'{D}/nss_non_linear_spectro.csv')
J2017_5 = dt.datetime(2017, 7, 2, 21, 0)
def date(d): return (J2017_5 + dt.timedelta(days=float(d))).strftime('%Y-%m-%d')

def kcap(N, std, err, span, P, seed=0):
    rng = np.random.default_rng(seed)
    for K in np.arange(0, 60, 0.05):
        t = rng.uniform(0, span, (4000, N)); ph = rng.uniform(0, 2 * np.pi, (4000, 1))
        v = K * np.sin(2 * np.pi * t / P + ph) + rng.normal(0, err, (4000, N))
        if (v.std(axis=1, ddof=1) > std).mean() >= 0.95: return round(float(K), 2)
    return None

PLANETS = {'Marathon': [27.4840], 'Scorch': [11.2432], 'Solo': [118.0, 166.0], 'Pebble': [13.1743],
           'Shadow': [11.1827], 'Blaze': [6.1682], 'Coinflip': [2.68122], 'Dusk': [3.6727], 'Sprint': [1.47422]}
out = {}
for name, v in idmap.items():
    r = {'dr3': v['dr3'], 'dr4': v['dr4']}
    for sid in v['dr4']:
        a = ast[ast.source_id == sid].iloc[0]
        r['ruwe'] = round(float(a.ruwe), 2)
        r['orbits'] = []
        for _, o in orb[orb.source_id == sid].iterrows():
            e = {'type': o.solution_type, 'period': round(o.period, 3), 'period_error': None if pd.isna(o.period_error) else round(o.period_error, 3),
                 'ecc': round(o.eccentricity, 3), 'ecc_error': None if pd.isna(o.eccentricity_error) else round(o.eccentricity_error, 3)}
            if pd.notna(o.semi_major_axis): e.update(loop_mas=round(o.semi_major_axis, 3), loop_error=round(o.semi_major_axis_error, 3),
                                                     tilt=round(o.inclination, 1), tilt_error=round(o.inclination_error, 1))
            if pd.notna(o.semi_amplitude_primary): e.update(K1=round(o.semi_amplitude_primary, 2), K1_error=round(o.semi_amplitude_primary_error, 2))
            if pd.notna(o.t_periastron) and o.period > 100:
                n = np.arange(-6, 7); t = o.t_periastron + n * o.period
                e['closest_passes'] = [date(x) for x in t if -1300 < x < 1300]
                e['closest_pass_error_d'] = None if pd.isna(o.t_periastron_error) else round(o.t_periastron_error, 1)
            e['significance'] = round(o.significance, 1)
            r['orbits'].append(e)
        r['acceleration'] = [{'type': x.solution_type, 'significance': round(x.significance, 1)} for _, x in acc[acc.source_id == sid].iterrows()]
        r['speed_trend'] = [{'type': x.solution_type, 'subtype': x.subtype} for _, x in nl[nl.source_id == sid].iterrows()]
        q = rvs[rvs.source_id == sid]
        if len(q) and q.iloc[0].rv_nb_transits > 0:
            q = q.iloc[0]
            r['speeds'] = {'n': int(q.rv_nb_transits), 'std': round(q.rv_std_dev, 2), 'mean_error': round(q.rv_mean_of_errors, 2),
                           'chi2_p': float(q.rv_chisq_pvalue), 'span_d': round(q.rv_time_duration, 0), 'grvs_mag': round(q.grvs_mag, 2)}
            if name in PLANETS:
                caps = {}
                for P in PLANETS[name]:
                    for PP in ([P, 2 * P] if name != 'Solo' else [P]):
                        caps[f'{PP:g}'] = [kcap(int(q.rv_nb_transits), q.rv_std_dev, q.rv_mean_of_errors, q.rv_time_duration, PP),
                                           kcap(int(q.rv_nb_transits), q.rv_std_dev, 0.0, q.rv_time_duration, PP)]
                r['swing_cap95_kms'] = caps
    out[name] = r
    print(name, json.dumps(r))
json.dump(out, open(f'{D}/../measured.json', 'w'), indent=1)
