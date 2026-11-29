"""Record the deep-test rows and final verdict of this search's one cheap-gate survivor (TIC 229762720)."""
import sys, os, json
sys.path.insert(0, os.environ['TT_TOOLS'])
from transit import record
from transit.outcome import Check
rec = record.Recorder('af-dwarfs-north-cvz', 'deep_tests_v7', os.environ['TT_MODEL'], data_kind='real', source='searches/TTS-0078')
for tic in (229762720,):
    d = json.load(open(f'out/deep_{tic}.json'))
    sid = f"P={d['V']['P']:.5f}d"
    rec.checks(tic, sid, [Check(**c) for c in d['checks']])
    rec.verdict(tic, sid, 'fail', 'ruled out by deep tests: ' + d['overall'][1])
print(rec.flush())
