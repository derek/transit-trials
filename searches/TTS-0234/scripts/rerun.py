"""Q-0022: re-judge TIC 178534327 (TTS-0149) with the pinned DIPLO's newest cutoffs (periodic_gates_v11, deep_tests_v14).
Uses the saved search peaks (TTS-0149/data/search.jsonl.gz), cheap tests first, then deep tests without TRICERATOPS.
  python3 rerun.py OUT_DIR"""
import sys, json, gzip, yaml, os, time
import gates
from transit import pipeline, paths
from transit.outcome import jsonable
out = sys.argv[1]; os.makedirs(out, exist_ok=True)
TIC = 178534327
cal = gates.load('periodic_gates', 11)
recs = [json.loads(l) for l in gzip.open('../../TTS-0149/data/search.jsonl.gz', 'rt')]
recs = [r for r in recs if r['tic'] == TIC]
print('records', len(recs), flush=True)
rows = []
for r in recs:
    rows += pipeline.triage_star(r, cal, invert=False, sde_floor=8.0)
json.dump(jsonable(rows), open(f'{out}/triage_v11.json', 'w'), indent=1, default=str)
for x in rows:
    v = x.get('vet') or {}
    print('ROW P=%s verdict=%s' % (v.get('P'), x.get('verdict')), [o[:3] for o in x.get('outcomes', []) if o[1] != 'pass'], 'dup_of', x.get('dup_of'), flush=True)
deep = yaml.safe_load(open(paths.cal_path('deep_tests_v14.yaml')))
for x in rows:
    v = x.get('vet') or {}
    if abs(v.get('P', 0) / 5.585 - 1) < 0.01 and x.get('verdict') == 'PASS':
        t = time.time()
        checks, det = pipeline.deep_periodic(TIC, v, deep, run_triceratops=False)
        for c in checks: print('DEEP', c.test, c.outcome, str(c.value)[:30], '|', str(c.reason)[:200], flush=True)
        json.dump(jsonable(dict(checks=[c.__dict__ for c in checks], details=det)), open(f'{out}/deep_v14.json', 'w'), indent=1, default=str)
        print('deep seconds', round(time.time() - t))
