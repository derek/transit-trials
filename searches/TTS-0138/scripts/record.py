"""Write TTS-0138's rows to the shared verdicts table: the cheap tests from the automatic run (diplo/results.json),
the deep tests at NASA's schedule (data/deep_at_toi_ephemeris.json, information only: recorded under signal id
P29.8719-toi), and one verdict row. Run once, from the repository root."""
import json
from transit import record
from transit.outcome import Check

TIC = 138588540
cheap = json.load(open('searches/TTS-0138/diplo/results.json'))['signals'][0]['checks']
deep = json.load(open('searches/TTS-0138/data/deep_at_toi_ephemeris.json'))['checks']
rec = record.Recorder(sample='TTS-0138_toi-1434', threshold_version='periodic_gates_v7+deep_tests_v8',
                      model='claude-opus-5-5', data_kind='real', source='searches/TTS-0138')


def mk(c, note=''):
    return Check(c['test'], c['outcome'], c['value'], c['cut'], (note + (c.get('reason') or ''))[:400], extra=c.get('extra') or {})


rec.checks(TIC, 'P29.8705', [mk(c) for c in cheap])
rec.checks(TIC, 'P29.8719-toi', [mk(c, 'information only, deep tests at NASA TOI schedule: ') for c in deep])
rec.verdict(TIC, 'P29.8705', 'unmeasured', 'Unconfirmed signal (TOI-1434.01, case TTC-0040). DIPLO automatic tier Ruled out '
            '(G1 single event 0.56, out-of-dip chi2 3.75, SDE 10.1 < 12.0). Dips real one by one (S/N 13-21) but S21/S41 '
            'arrive ~4.3/2.9 h late (timing shifts), so fold-based tests are unreliable; at TOI schedule density, LEO FA and '
            'holdout fail, TRICERATOPS FPP 0.041 (20 runs). Not a rule change.')
print(rec.flush())
