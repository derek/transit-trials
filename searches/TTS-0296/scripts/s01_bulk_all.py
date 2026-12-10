"""Read Gaia DR4 epoch speeds (Spectroscopy/RvsEpochParametersSingle) for every star of gaia_dr4_transit.csv, grouped by bulk file.
Usage: s01_bulk_all.py [LIMIT_FILES]. Output data/rv_all.parquet, data/s01_log.json. Resumable (data/rv_parts/)."""
import sys, os, json, time, csv, pyarrow as pa, pyarrow.parquet as pq
from concurrent.futures import ThreadPoolExecutor
from collections import defaultdict
sys.path.insert(0, os.path.dirname(__file__)); import rr
H = os.path.dirname(os.path.dirname(__file__)) + '/'
os.makedirs(H + 'data/rv_parts', exist_ok=True)
B = '0123456789AB'
def reg(sid):
    hp = sid >> 35; return B[hp >> 24] + ''.join(str((hp >> 2*(12-k)) & 3) for k in range(1, 13))
sids = [int(r['source_id']) for r in csv.DictReader(open('/mnt/project-files/shared-data/lists/gaia_dr4/gaia_dr4_transit.csv'))]
files = [l.split('\t')[0][2:] for l in open(H + 'data/_rv_sizes.txt') if 'parquet' in l]
g = defaultdict(list)
for s in sids:
    n = reg(s)
    for f in files:
        if n.startswith(f.split('region=')[1].split('/')[0]): g[f].append(s)
items = sorted(g.items())
if len(sys.argv) > 1: items = items[:int(sys.argv[1])]
T = 'Spectroscopy/RvsEpochParametersSingle/'
def one(it):
    f, ss = it; out = H + 'data/rv_parts/' + f.replace('/', '_') + '.json'
    if os.path.exists(out): return json.load(open(out))
    for a in range(3):
        try:
            t, schema, n, ng, nw = rr.rows(T + f, ss)
            break
        except Exception as e:
            err = repr(e)[:200]; t = 'ERR'
    if t == 'ERR': return dict(f=f, error=err, n_req=len(ss))
    r = dict(f=f, n_req=len(ss), bytes=n, rows=0 if t is None else t.num_rows)
    if t is not None: pq.write_table(t, out.replace('.json', '.parquet'))
    json.dump(r, open(out, 'w')); return r
t0 = time.time(); res = []
with ThreadPoolExecutor(16) as ex:
    for i, r in enumerate(ex.map(one, items)):
        res.append(r)
        if i % 50 == 0: print(i, len(items), round(time.time()-t0), 's', sum(x.get('bytes', 0) for x in res)//10**6, 'MB', flush=True)
print('errors', [r for r in res if 'error' in r][:5], sum('error' in r for r in res))
parts = [pq.read_table(H + 'data/rv_parts/' + f) for f in sorted(os.listdir(H + 'data/rv_parts')) if f.endswith('.parquet')]
if parts:
    tab = pa.concat_tables(parts, promote_options='default'); pq.write_table(tab, H + 'data/rv_all.parquet')
    print('rows', tab.num_rows, 'stars with speeds', len(set(tab['source_id'].to_pylist())))
json.dump(dict(files=len(items), seconds=time.time()-t0, results=res), open(H + 'data/s01_log.json', 'w'))
