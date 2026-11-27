"""Verdict rows for the information-only deep tests on the two leads (s07 + s08). Every row is
recorded as measured; the star's verdict stays 'fail' (gate G3_size), so nothing here is a pass of the chain.
   TT_MODEL=<id> python3 scripts/record_deep.py"""
import json, os, sys
sys.path.insert(0, '/home/user/transit-trial/tools')
from transit import record
rec = record.Recorder('gaia-dr3-transit-candidates-deep-info', 'deep_tests_v3 (information only; verdict stays G3_size fail)',
                      os.environ['TT_MODEL'], data_kind='real', source='searches/gaia-transit-candidates-2026-11-27')
for tic in (93622019, 445886244):
    d = json.load(open(f'data/deep_info/{tic}.json')); sid = f"P={d['V']['P']:.5f}d"
    checks = [c for c in d['checks'] if c['test'] != 'fpp.triceratops'] + [json.load(open(f'data/deep_info/{tic}_triceratops.json'))]
    for c in checks:
        v = c.get('value'); v = v if isinstance(v, (int, float)) else None
        o = c['outcome'] if c['outcome'] in ('pass', 'fail', 'unmeasured', 'info') else 'info'
        if o == 'pass' and v is None: o = 'info'
        rec.run.add(tic, c['test'], o, value=v, threshold=str(c.get('cut', ''))[:200], reason=str(c.get('reason', ''))[:300], signal_id=sid)
print(rec.flush())
