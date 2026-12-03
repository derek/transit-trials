"""Verdicts rows for the 25 stars scored in TTS-0163: one row per star: gaia.dr4_orbit_forecast for the multi-star forecasts,
gaia.dr4_rv_swing for the planet candidates' speed-swing forecasts, mirroring the Status
line written in docs/gaia_dr4_predictions.md (confirmed = pass, missed = fail, unmeasured = unmeasured).
Numbers come from ../data/measured.json (s02_measure.py).
Usage: CODE_VERSION='<sha> claude-opus-5-5 searches/TTS-0163' python3 s03_record.py"""
import os, sys, json, re
sys.path.insert(0, '/mnt/project-files/shared-data')
import verdicts as vd
HERE = os.path.dirname(os.path.abspath(__file__))
m = json.load(open(os.path.join(HERE, '..', 'data', 'measured.json')))
TIC = {'Waltz': 237290473, 'Beacon': 233193944, 'Chorus': 470124714, 'Glare': 418292424, 'Huddle': 427240420,
       'Anchor': 255921197, 'Sway': 350132371, 'Mask': 382068562, 'Graze': 53820968, 'Stowaway': 64143368,
       'BD+81 47': 396486931, 'HD 210055': 270204401, 'TIC 366972961': 366972961, 'HD 228426': 312230566,
       'V919 Cep': 434437489, 'TIC 304862653': 304862653, 'Marathon': 25154148, 'Scorch': 177037840,
       'Solo': 193980106, 'Pebble': 235057120, 'Shadow': 237926599, 'Blaze': 238334463, 'Coinflip': 279475441,
       'Dusk': 384482338, 'Sprint': 445886244}
# outcome per star, as judged in docs/gaia_dr4_predictions.md (2026-12-03)
OUT = {'confirmed': 'pass', 'missed': 'fail', 'unmeasured': 'unmeasured'}
JUDGED = dict(Waltz='missed', Beacon='confirmed', Chorus='missed', Glare='confirmed', Huddle='confirmed',
              Anchor='confirmed', Sway='confirmed', Mask='confirmed', Graze='confirmed', Stowaway='confirmed',
              **{'BD+81 47': 'missed', 'HD 210055': 'missed', 'TIC 366972961': 'confirmed', 'HD 228426': 'missed',
                 'V919 Cep': 'missed', 'TIC 304862653': 'confirmed'},
              Marathon='confirmed', Scorch='confirmed', Solo='unmeasured', Pebble='confirmed', Shadow='unmeasured',
              Blaze='unmeasured', Coinflip='confirmed', Dusk='confirmed', Sprint='unmeasured')
run = vd.Run(sample='tts0163-dr4-forecast-scoring', code_version=os.environ.get('CODE_VERSION', ''),
             threshold_version='forecasts written before DR4: docs/gaia_dr4_predictions.md and each case.yaml predictions:',
             source='searches/TTS-0163/README.md')
for name, r in m.items():
    test = 'gaia.dr4_rv_swing' if 'swing_cap95_kms' in r else 'gaia.dr4_orbit_forecast'
    run.add(TIC[name], test, OUT[JUDGED[name]], value=JUDGED[name], gaia_dr3=r['dr3'],
            signal_id=f'{name}: Gaia DR4 forecast', reason=json.dumps({k: r[k] for k in r if k not in ('dr3',)})[:900])
print(len(run.rows), 'rows ->', run.flush())
