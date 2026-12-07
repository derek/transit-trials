"""Write TTS-0220's deep-test rows for TIC 230396132 to the shared verdicts table (one row per test, plus the final
verdict and TRICERATOPS as unmeasured: hourly runs never run it).
  TT_MODEL=<model> python3 scripts/record.py"""
import sys, os, json, types
sys.path.insert(0, '/mnt/project-files/shared-data')
import verdicts as vd
from transit import record
d = json.load(open('data/deep.json'))
rec = record.Recorder('follow-up-TTS-0147', 'deep_tests_v13', os.environ['TT_MODEL'], data_kind='real',
                      source='searches/TTS-0220', vd=vd)
sid = f"P={d['V']['P']:.5f}d"
checks = [types.SimpleNamespace(**{**c, 'extra': c.get('extra') or {}}) for c in d['checks']]
checks.append(types.SimpleNamespace(test='fpp.triceratops', outcome='unmeasured', value=None, cut='',
              reason='not run: hourly runs never run TRICERATOPS (runbook rule 5); not needed, already ruled out', extra={}))
rec.checks(d['tic'], sid, checks)
rec.verdict(d['tic'], sid, 'fail', 'ruled out by deep tests: dip too long for this star (density fit 0.37 vs star 2.98 solar, '
            'outside the 0.18-1.47 range the dip allows) and LEO-Vetter false-alarm flag; pixel test not measured')
print(rec.flush())
