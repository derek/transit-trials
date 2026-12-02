"""Write deep-test rows for one signal to the shared verdicts table.
  TT_MODEL=<model> python3 record_deep.py SAMPLE TIC P "<final verdict>" "<reason>" FILE [FILE ...]
FILE = side_TIC.json, out/deep_TIC.json or leo_TIC.json; a later file's row wins for the same test (so pass the full
deep_periodic output last if it finished). Copied from searches/TTS-0140 (source path TTS-0145), originally searches/TTS-0115/scripts/record_deep.py (source path changed again for TTS-0135)."""
import sys, os, json, types
sys.path.insert(0, '/mnt/project-files/shared-data')
import verdicts as vd
from transit import record
sample, tic, P, final, why = sys.argv[1], int(sys.argv[2]), float(sys.argv[3]), sys.argv[4], sys.argv[5]
rows = {}
for fn in sys.argv[6:]:
    for c in json.load(open(fn))['checks']:
        rows[c['test']] = c
rec = record.Recorder(sample, 'deep_tests_v8', os.environ['TT_MODEL'], data_kind='real', source='searches/TTS-0145', vd=vd)
sid = f'P={P:.5f}d'
rec.checks(tic, sid, [types.SimpleNamespace(**{**c, 'extra': c.get('extra') or {}}) for c in rows.values()])
if final:
    rec.verdict(tic, sid, final, why)
print(rec.flush())
