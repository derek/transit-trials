"""Gaia DR4 G snapshots for the all 1,007 vari_planetary_transit stars, from ESA's bulk EpochPhotometry files (range reads), grouped by
file region so each file is scanned once. Plus their vari_planetary_transit rows (Heidelberg TAP, ESA TAP as the other copy).
Writes data/epochs.parquet (source_id, g_obs_time, g_flux) and data/vpt.csv."""
import sys, io, time, requests, pandas as pd, pyarrow as pa, pyarrow.parquet as pq
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, __file__.rsplit('/', 1)[0]); import rr
V = pd.read_csv('data/vpt.csv'); ids = [int(x) for x in V.source_id]
files = [l.split('\t')[0][2:] for l in open(sys.argv[1]) if 'parquet' in l]
B = '0123456789AB'; reg = {}
for f in files: reg.setdefault(f.split('region=')[1].split('/')[0], []).append(f)
def region(s):
    hp = s >> 35; n = B[hp >> 24] + ''.join(str((hp >> 2*(12-k)) & 3) for k in range(1, 13))
    return [r for r in reg if n.startswith(r)][0]
jobs = {}
for s in ids: jobs.setdefault(region(s), []).append(s)
tasks = [(f, ss) for r, ss in jobs.items() for f in reg[r]]
print(len(ids), 'stars', len(jobs), 'regions', len(tasks), 'files')
def one(a):
    f, ss = a
    for k in range(3):
        try:
            t = rr.rows('Photometry/EpochPhotometry/' + f, ss, cols=['source_id', 'g_obs_time', 'g_flux'])[0]; return t
        except Exception as e:
            err = e; time.sleep(3)
    print('FAIL', f, err); return None
t0 = time.time()
with ThreadPoolExecutor(16) as ex: res = list(ex.map(one, tasks))
T = pa.concat_tables([t for t in res if t is not None]); pq.write_table(T, 'data/epochs.parquet')
print('rows', T.num_rows, 'stars found', len(set(T['source_id'].to_pylist())), 'of', len(ids), round(time.time()-t0), 's')
