"""Read one source's rows from any Gaia DR4 bulk Parquet table (HTTP range reads, region rule from TTS-0151; rr.py copied unchanged).
Usage: s01_gaia_bulk.py TABLE_DIR SOURCE_ID SIZES_TXT OUT_PARQUET   e.g. TABLE_DIR = Spectroscopy/RvsEpochParametersSingle"""
import sys, pyarrow.parquet as pq
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, __file__.rsplit('/', 1)[0]); import rr
table, sid = sys.argv[1], int(sys.argv[2]); B = '0123456789AB'; hp = sid >> 35
name = B[hp >> 24] + ''.join(str((hp >> 2*(12-k)) & 3) for k in range(1, 13))
files = [l.split('\t')[0][2:] for l in open(sys.argv[3]) if 'parquet' in l]
files = [f for f in files if name.startswith(f.split('region=')[1].split('/')[0])]
print(len(files), 'files in region')
def one(f):
    t, schema, n, ng, nw = rr.rows(table + '/' + f, [sid])
    return f, t, n
with ThreadPoolExecutor(8) as ex:
    res = list(ex.map(one, files))
hits = [(f, t) for f, t, n in res if t is not None and t.num_rows]
print('bytes read', sum(r[2] for r in res), 'hits', [h[0] for h in hits])
if not hits:
    print('NO ROWS for', sid); sys.exit(2)
assert len(hits) == 1, hits
pq.write_table(hits[0][1], sys.argv[4]); print(hits[0][1].num_rows, 'rows'); print(hits[0][1].schema)
