"""Write TTS-0136's rows to the shared verdicts table: the cheap tests (diplo/results.json), the deep tests
(data/deep.json, the standard run; the supplementary run is not recorded) and one verdict row. Run once.

TRICERATOPS returned a uniform answer (FPP 0.80 in all 20 runs, every scenario 1/15), so its row is recorded as
unmeasured, with the raw numbers in the reason, never as a value."""
import json, os
from transit import record
from transit.outcome import Check, UNMEASURED

here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TIC, SIG = 190721237, 'P12.9267'
cheap = json.load(open(os.path.join(here, 'diplo/results.json')))['signals'][0]['checks']
deep = json.load(open(os.path.join(here, 'data/deep.json')))
rec = record.Recorder(sample='TTS-0136_toi-2670', threshold_version='periodic_gates_v7+deep_tests_v8',
                      model='claude-opus-5-5', data_kind='real', source='searches/TTS-0136')


def mk(c):
    if c['test'] == 'fpp.triceratops':
        ex = c.get('extra') or {}
        if ex.get('FPP_sd', 1) < 1e-9 and len(set(round(x[2], 9) for x in ex.get('top', []))) == 1:
            return Check(c['test'], UNMEASURED, None, c['cut'],
                         'not measured: uniform answer in all runs (FPP 0.80, NFPP 0, every scenario 1/15; '
                         'most likely the TIC has no star mass). ' + (c['reason'] or '')[:150])
    return Check(c['test'], c['outcome'], c['value'], c['cut'], c['reason'], extra=c.get('extra') or {})


rec.checks(TIC, SIG, [mk(c) for c in cheap] + [mk(c) for c in deep['checks']])
rec.verdict(TIC, SIG, 'unmeasured', 'Unconfirmed signal (TOI-2670.01): dip real, HARPS rules out a star on the bright star; '
            'density, LEO-Vetter and TRICERATOPS not measured (no TIC mass); 0.19" companion may host the dip.')
print(rec.flush())
