"""DR4 epoch radial velocities (ESA bulk RvsEpochParametersSingle) for the 38 dark-companion stars."""
import sys, os, csv, pyarrow.parquet as pq
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import rr
files = [l.split('\t')[0][2:] for l in open('/tmp/bh/rvsizes.txt') if 'parquet' in l]
regions = {}
for f in files: regions.setdefault(f.split('region=')[1].split('/')[0], []).append(f)
B = '0123456789AB'
def region(sid):
    hp = sid >> 35; s = B[hp >> 24] + ''.join(str((hp >> 2*(12-k)) & 3) for k in range(1, 13))
    m = [r for r in regions if s.startswith(r)]; return m[0] if len(m) == 1 else None
sids = [int(r['source_id']) for r in csv.DictReader(open('../TTS-0253/data/sample.csv'))]
os.makedirs('data/rv', exist_ok=True)
def go(sid):
    reg = region(sid)
    if reg is None: return sid, 'no region'
    for f in regions[reg]:
        try: t = rr.rows('Spectroscopy/RvsEpochParametersSingle/' + f, [sid])[0]
        except Exception as e: continue
        if t is not None: pq.write_table(t, f'data/rv/{sid}.parquet'); return sid, f'{t.num_rows} rows'
    return sid, 'none'
with ThreadPoolExecutor(6) as ex:
    for r in ex.map(go, sids): print(*r, flush=True)
