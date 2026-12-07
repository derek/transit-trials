"""Read Gaia DR4 epoch photometry for one source from ESA's bulk Parquet files (HTTP range reads; DataLink answered 503).
Region rule and range reader from TTS-0151 (rr.py copied unchanged). Usage: s01_gaia_epochs.py SOURCE_ID SIZES_TXT OUT_PARQUET"""
import sys, pyarrow as pa, pyarrow.parquet as pq
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, __file__.rsplit('/', 1)[0]); import rr
sid = int(sys.argv[1]); B = '0123456789AB'; hp = sid >> 35
name = B[hp >> 24] + ''.join(str((hp >> 2*(12-k)) & 3) for k in range(1, 13))
files = [l.split('\t')[0][2:] for l in open(sys.argv[2]) if 'parquet' in l]
files = [f for f in files if name.startswith(f.split('region=')[1].split('/')[0])]
print(len(files), 'files in region')
def one(f):
    t, schema, n, ng, nw = rr.rows('Photometry/EpochPhotometry/' + f, [sid])
    return f, t, n, nw
with ThreadPoolExecutor(8) as ex:
    res = list(ex.map(one, files))
hits = [(f, t) for f, t, n, nw in res if t is not None]
print('bytes read', sum(r[2] for r in res), 'hits', [h[0] for h in hits])
assert len(hits) == 1, hits
pq.write_table(hits[0][1], sys.argv[3]); print(hits[0][1].schema)
