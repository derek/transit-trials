"""Fetch DR4 epoch astrometry (ESA bulk Parquet, EpochAstrometryGoldenSample) for the screened dark-companion stars.
Usage: s00_fetch.py CANDIDATES_CSV(sid column) OUTDIR. Data source: cdn.gea.esac.esa.int (ESA bulk files; TAP not used)."""
import sys, os, csv, requests, pyarrow.parquet as pq
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, os.path.dirname(__file__)); import rr
BASE = 'https://cdn.gea.esac.esa.int/Gaia/gdr4/Golden_sample/EpochAstrometryGoldenSample/'
if not os.path.exists('/tmp/bh/eagsizes.txt'):
    open('/tmp/bh/eagsizes.txt', 'w').write(requests.get(BASE + '_data_file_sizes.txt', timeout=120).text)
files = [l.split('\t')[0][2:] for l in open('/tmp/bh/eagsizes.txt') if 'parquet' in l]
regions = {}
for f in files: regions.setdefault(f.split('region=')[1].split('/')[0], []).append(f)
B = '0123456789AB'
def region(sid):
    hp = sid >> 35; s = B[hp >> 24] + ''.join(str((hp >> 2*(12-k)) & 3) for k in range(1, 13))
    m = [r for r in regions if s.startswith(r)]; assert len(m) == 1, (sid, m); return m[0]
sids = [int(r['source_id']) for r in csv.DictReader(open(sys.argv[1]))]
os.makedirs(sys.argv[2], exist_ok=True)
def go(sid):
    out = os.path.join(sys.argv[2], f'{sid}.parquet')
    if os.path.exists(out): return sid, 'cached'
    for f in regions[region(sid)]:
        try:
            t = rr.rows('Golden_sample/EpochAstrometryGoldenSample/' + f, [sid])[0]
        except Exception as e:
            continue
        if t is not None:
            pq.write_table(t, out); return sid, f'{t.num_rows} rows'
    return sid, 'none'
with ThreadPoolExecutor(6) as ex:
    for sid, r in ex.map(go, sids): print(sid, r, flush=True)
