"""Re-search stars whose first search hit a transient archive error (MAST returned an error for one sector
file; the same files downloaded fine minutes later). Writes run/search_retry.jsonl (renamed search_9_retry.jsonl so the part-file glob reads it); run/search_inv_retry.jsonl was dropped because the upside-down searches of these stars had already succeeded
and removes the error rows from the original part files (kept in run/search_errors_first_try.jsonl).
   cd data && python3 ../scripts/retry.py"""
import sys, os, json, glob
sys.path.insert(0, os.environ.get('TT_TOOLS', '/home/user/transit-trial/tools'))
from transit import pipeline
from transit.outcome import jsonable
from concurrent.futures import ProcessPoolExecutor
bad = []
for f in sorted(glob.glob('run/search_[0-9].jsonl')) + sorted(glob.glob('run/search_inv_[0-9].jsonl')):
    rows = [json.loads(l) for l in open(f)]
    bad += [r for r in rows if 'error' in r]
    with open(f, 'w') as fh:
        for r in rows:
            if 'error' not in r: fh.write(json.dumps(r) + '\n')
with open('run/search_errors_first_try.jsonl', 'a') as fh:
    for r in bad: fh.write(json.dumps(r) + '\n')
tics = sorted({r['tic'] for r in bad})
print('retry', tics, flush=True)
def one(t): return jsonable(pipeline.search_star(t)), jsonable(pipeline.search_star(t, invert=True))
with ProcessPoolExecutor(3) as ex, open('run/search_retry.jsonl', 'w') as A, open('run/search_inv_retry.jsonl', 'w') as B:
    for a, b in ex.map(one, tics):
        A.write(json.dumps(a) + '\n'); B.write(json.dumps(b) + '\n')
print('done', flush=True)
