"""Step 2: fetch SPOC 2-min light curves for a slice of the hot-subdwarf sample through the shared cache
(sectors from the TESS 2-min target lists). Errors are logged and later recorded as 'unmeasured'."""
import sys, json, time, pandas as pd
sys.path.insert(0, '/mnt/project-files/shared-data'); import lccache as lc
from concurrent.futures import ThreadPoolExecutor, as_completed
m = pd.read_csv(sys.argv[1])
jobs = [(int(r.tic), [int(s) for s in str(r.sectors).split(',')]) for r in m.itertuples()]
print(len(jobs), 'stars', flush=True)
out = open('fetch_log.jsonl', 'a'); t0 = time.time(); n = 0
def one(j):
    tic, secs = j
    try:
        d = lc.lightcurve(tic, 'spoc2min', sectors=secs, workers=4)
        return dict(tic=tic, ok=d.sectors, none=d.meta.get('sectors_none', []))
    except Exception as e:
        return dict(tic=tic, err=repr(e)[:300])
with ThreadPoolExecutor(8) as ex:
    for f in as_completed([ex.submit(one, j) for j in jobs]):
        out.write(json.dumps(f.result(), default=int) + '\n'); n += 1
        if n % 100 == 0: out.flush(); print(n, round(time.time() - t0), flush=True)
lc.flush_index(); print('done', time.time() - t0, flush=True)
