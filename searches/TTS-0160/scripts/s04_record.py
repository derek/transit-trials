"""Verdicts rows for BB Men (TIC 141975903) from ../data/gaia_timing.json and ../data/gaia_dr4/*.csv.
Usage: CODE_VERSION='<sha> claude-opus-5-5 searches/TTS-0160' python3 s04_record.py"""
import os, sys, json
import pandas as pd
sys.path.insert(0, '/mnt/project-files/shared-data')
import verdicts as vd
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'data') + '/'
g = json.load(open(D + 'gaia_timing.json'))
a = pd.read_csv(D + 'gaia_dr4/all_source_astrometry.csv').iloc[0]
nb = pd.read_csv(D + 'gaia_dr4/dr3_neighbourhood.csv').iloc[0]
TIC, DR3 = 141975903, 5261762892438749696
sig = 'TTS-0091 eclipse-timing cycle 1871 d / 235 s (third-star lead)'
run = vd.Run(sample='tts0160-bbmen-dr4-forecast', code_version=os.environ.get('CODE_VERSION', ''),
             threshold_version='forecast written before DR4 in searches/TTS-0091/README.md (30 Nov 2026)',
             source='searches/TTS-0160/README.md')
run.add(TIC, 'gaia.dr4_id_match', 'info', value=round(float(nb.angular_distance) * 1000, 1), gaia_dr3=DR3, signal_id=sig,
        reason=f'dr3_neighbourhood probable_match, DR4 id = DR3 id, {nb.angular_distance:.2f}" (epoch-propagated)')
run.add(TIC, 'gaia.dr4_nss', 'fail', value='none', threshold='forecast: an orbit of ~4-6 yr', gaia_dr3=DR3, signal_id=sig,
        reason='no row in DR4 nss_two_body_orbit, nss_acceleration_astro, nss_multiple_orbits (ARI), nss_non_linear_spectro, '
               'nss_masses or nss_multiplicity (ESA bulk Parquet, region 9020 orbit/acceleration files read in full: 6,135 / '
               '4,547 rows, not this star; Metronome orbit returned as positive control); all_source_flags non_single_star 0. '
               'DR3 had an Acceleration9 solution (significance 20.8)')
run.add(TIC, 'gaia.dr4_ruwe', 'info', value=round(float(a.ruwe), 3), threshold='<= 1.4 (literature)', gaia_dr3=DR3, signal_id=sig,
        reason=f'DR4 RUWE {a.ruwe:.2f} (DR3 3.2), excess noise {a.astrometric_excess_noise:.2f} mas, single-star solution: '
               'motion still poorly fitted, but Gaia published no orbit or acceleration; a 32%-variable contact binary, '
               'cause unmeasured')
run.add(TIC, 'gaia.dr4_orbit_forecast', 'unmeasured', gaia_dr3=DR3, signal_id=sig,
        reason='no DR4 orbit to compare with the forecast period (4-6 yr) and photocentre size (~2 mas or more)')
f1, f2 = g['gaia_first_half'], g['gaia_second_half']
p1, p2 = g['tess_model_predictions_s']['gaia_first_half'], g['tess_model_predictions_s']['gaia_second_half']
miss = max(abs(p1['parabola_plus_cycle'] - f1['oc_s']), abs(p2['parabola_plus_cycle'] - f2['oc_s'])) / 60
run.add(TIC, 'etv.holdout_forecast', 'fail', value=round(miss, 1), threshold='within the spot scale (~1 min) plus errors',
        gaia_dr3=DR3, signal_id=sig,
        reason=(f"backward forecast into Gaia DR4 epoch photometry (2014-2019, before TESS): TTS-0091 parabola + 1871-d cycle "
                f"predicts {p1['parabola_plus_cycle']:.0f} s at {f1['year']:.1f} and {p2['parabola_plus_cycle']:.0f} s at "
                f"{f2['year']:.1f}; Gaia gives {f1['oc_s']:.0f}+-{f1['err_s']:.0f} s and {f2['oc_s']:.0f}+-{f2['err_s']:.0f} s "
                f"(later epoch overlaps TESS 2018-19 and agrees with it); the 2016 miss is {miss:.0f} min"))
print(len(run.rows), 'rows ->', run.flush())
