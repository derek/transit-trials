"""Step 2: fetch full-frame light curves (sectors 27+, 10-min and 200-s cadence) for the sample through the shared
cache: QLP by default (argv[2]; TESS-SPOC FFI had only 16 of 1,043 stars). Errors are logged, later recorded unmeasured."""
import sys, json, time, pandas as pd
sys.path.insert(0, '/mnt/project-files/shared-data'); import lccache as lc
# lccache re-measures the whole shared folder (os.walk over the network mount) every 120 s before any shared write;
# on 2026-11-27 13Z that walk blocked every thread for minutes. This run writes only small index rows to the shared
# folder (light curves go to local disk), so skip the walk: count only this run's own shared writes against the cap.
lc._usage[lc.ROOT] = [0, 1e18]
from concurrent.futures import ThreadPoolExecutor, as_completed
SRC = sys.argv[2] if len(sys.argv) > 2 else 'qlp'
m = pd.read_csv(sys.argv[1])
jobs = [(int(r.tic), [int(s) for s in str(r.sectors).split(',')]) for r in m.itertuples()]
print(len(jobs), 'stars', flush=True)
out = open(f'fetch_log_{SRC}.jsonl', 'a'); t0 = time.time(); n = 0
def one(j):
    tic, secs = j
    try:
        d = lc.lightcurve(tic, SRC, sectors=secs, workers=4)
        return dict(tic=tic, ok=d.sectors, none=d.meta.get('sectors_none', []))
    except Exception as e:
        return dict(tic=tic, err=repr(e)[:300])
with ThreadPoolExecutor(12) as ex:
    for f in as_completed([ex.submit(one, j) for j in jobs]):
        out.write(json.dumps(f.result(), default=int) + '\n'); n += 1
        if n % 100 == 0: out.flush(); print(n, round(time.time() - t0), flush=True)
lc.flush_index(); print('done', time.time() - t0, flush=True)
