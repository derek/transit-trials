"""Write TTS-0114's rows to the shared verdicts table: the cheap tests (diplo-qlp/results.json), the deep tests
(data/deep_qlp.json) and one verdict row. Run once."""
import json, os
from transit import record
from transit.outcome import Check

here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TIC, SIG = 358943696, 'P13.5627'
cheap = json.load(open(os.path.join(here, 'diplo-qlp/results.json')))['signals'][0]['checks']
deep = json.load(open(os.path.join(here, 'data/deep_qlp.json')))
rec = record.Recorder(sample='TTS-0114_exoplanet-watch', threshold_version='periodic_gates_v7+deep_tests_v8',
                      model='claude-opus-5-5', data_kind='real', source='searches/TTS-0114')
mk = lambda c: Check(c['test'], c['outcome'], c['value'], c['cut'], c['reason'], extra=c.get('extra') or {})
rec.checks(TIC, SIG, [mk(c) for c in cheap] + [mk(c) for c in deep['checks']])
rec.verdict(TIC, SIG, 'fail', 'ruled out as a planet: star density mismatch (fit 0.14 vs 0.40 solar) and size about 18-21 Earth radii; '
            'TRICERATOPS FPP 0.72 (20 runs), EB most likely. QLP light curves (no SPOC).')
print(rec.flush())
