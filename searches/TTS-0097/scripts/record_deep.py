"""Write the deep-test rows for one survivor to the shared verdicts table.
  TT_MODEL=<model> python3 record_deep.py TIC P side_TIC.json [deep_TIC.json] "<final verdict>" "<reason>"
Rows from deep.py (if it finished) win; side.py rows fill in only tests deep.py did not write."""
import sys, os, json, types
sys.path.insert(0, os.environ['TT_TOOLS'])
sys.path.insert(0, '/mnt/project-files/shared-data')
import verdicts as vd
from transit import record

tic, P, side_f = int(sys.argv[1]), float(sys.argv[2]), sys.argv[3]
deep_f = sys.argv[4] if len(sys.argv) > 6 else None
final, why = sys.argv[-2], sys.argv[-1]
rows = {}
if deep_f and os.path.exists(deep_f):
    for c in json.load(open(deep_f))['checks']:
        rows[c['test']] = c
for c in json.load(open(side_f))['checks']:
    rows.setdefault(c['test'], c)
rec = record.Recorder('subgiants-south-cvz-s5', 'deep_tests_v7', os.environ['TT_MODEL'], data_kind='real',
                      source='searches/TTS-0097', vd=vd)
sid = f'P={P:.5f}d'
rec.checks(tic, sid, [types.SimpleNamespace(**{**c, 'extra': c.get('extra') or {}}) for c in rows.values()])
rec.verdict(tic, sid, final, why)
print(rec.flush())
