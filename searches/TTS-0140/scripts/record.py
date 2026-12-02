"""Write TTS-0140's rows (case TTC-0041, Tremor: TOI-4505.01, TIC 150299840) to the shared verdicts table: the quick tests (diplo/results.json),
the deep tests (data/deep.json) and one verdict row. Run once."""
import json, os, sys
from transit import record
from transit.outcome import Check

here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TIC, SIG = 150299840, 'P19.4722'
cheap = json.load(open(os.path.join(here, 'diplo/results.json')))['signals'][0]['checks']
deep = json.load(open(os.path.join(here, 'data/deep.json')))
rec = record.Recorder(sample='TTS-0140_toi-4505', threshold_version='periodic_gates_v7+deep_tests_v8',
                      model='claude-opus-5-5', data_kind='real', source='searches/TTS-0140')
mk = lambda c: Check(c['test'], c['outcome'], c['value'], c['cut'], c['reason'], extra=c.get('extra') or {})
rec.checks(TIC, SIG, [mk(c) for c in cheap] + [mk(c) for c in deep['checks']])
rec.verdict(TIC, SIG, sys.argv[1], sys.argv[2])
print(rec.flush())
