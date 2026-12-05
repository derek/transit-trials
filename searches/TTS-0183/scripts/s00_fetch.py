"""Read Jitter's (Gaia 5283302527088185344) DR4 epoch astrometry rows from ESA bulk Parquet (region 9022, 12 files)."""
import sys, pyarrow.parquet as pq
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, '/home/user/transit-trials/searches/TTS-0183/scripts')
import rr
SID = 5283302527088185344
files = [f'Golden_sample/EpochAstrometryGoldenSample/data/region=9022/sector_001/EpochAstrometryGoldenSample_9022_001_{i:03d}.parquet' for i in range(1, 13)]
def go(f):
    try:
        t = rr.rows(f, [SID])[0]; return f, t
    except Exception as e:
        return f, repr(e)
with ThreadPoolExecutor(6) as ex:
    for f, t in ex.map(go, files):
        print(f[-12:], 'none' if t is None else (t if isinstance(t, str) else t.num_rows))
        if t is not None and not isinstance(t, str):
            pq.write_table(t, sys.argv[1]); print('saved', f); break
