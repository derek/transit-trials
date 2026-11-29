"""Record the deep-test rows and final verdicts of this search's cheap-gate survivors."""
import sys, os, json
sys.path.insert(0, os.environ['TT_TOOLS'])
from transit import record
from transit.outcome import Check
rec = record.Recorder('nearby-20pc-census', 'deep_tests_v6', os.environ['TT_MODEL'], data_kind='real', source='searches/TTS-0070')
for tic in (355815567, 258822427):
    d = json.load(open(f'out/deep_{tic}.json'))
    sid = f"P={d['V']['P']:.5f}d"
    rec.checks(tic, sid, [Check(**c) for c in d['checks']])
    leo = next(c for c in d['checks'] if c['test'] == 'vet.leo')
    m = leo['extra']['metrics']
    why = f"ruled out by LEO-Vetter: false alarm (FA flag; dip-to-dip consistency CHI {m['CHI']:.1f}, MES {m['MES']:.1f})"
    ho = next(c for c in d['checks'] if c['test'] == 'holdout.split_half')
    if ho['reason'].startswith('Recorded only, not part of the verdict. Result: fail'):
        why += '; held-out half shows no dip (recorded only)'
    rec.verdict(tic, sid, 'fail', why)
print(rec.flush())
