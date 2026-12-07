"""Gaia DR4 G snapshots for the 153 measured clean Gaia-TROI stars, from ESA's bulk EpochPhotometry files (range reads), grouped by
file region so each file is scanned once. Plus their vari_planetary_transit rows (Heidelberg TAP, ESA TAP as the other copy).
Writes data/epochs.parquet (source_id, g_obs_time, g_flux) and data/vpt.csv."""
import sys, io, time, requests, pandas as pd, pyarrow as pa, pyarrow.parquet as pq
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, __file__.rsplit('/', 1)[0]); import rr
S = pd.read_csv('/home/user/transit-trials/ops/astrobot/dr4_scout/gaia_vs_tess/stars.csv'); S = S[S.clean == True]
L = pd.read_csv('/home/user/transit-trials/ops/astrobot/dr4_scout/gaia_troi_not_on_nasa_toi_lists.csv', dtype={'source_id': str})
sid = dict(zip(L.gaia_candidate_id, L.source_id.astype('int64'))); ids = [sid[g] for g in S.gaia]
q = 'SELECT * FROM gaiadr4.vari_planetary_transit WHERE source_id IN (%s)' % ','.join(map(str, ids))
for url in ('https://gaia.ari.uni-heidelberg.de/tap/sync', 'https://gea.esac.esa.int/tap-server/tap/sync'):
    try:
        r = requests.post(url, data=dict(REQUEST='doQuery', LANG='ADQL', FORMAT='csv', QUERY=q), timeout=120)
        if r.status_code == 200 and r.text.startswith(('source_id', '"source_id')):
            V = pd.read_csv(io.StringIO(r.text)); V['tap'] = url; break
    except Exception as e: print(url, e)
V.to_csv('data/vpt.csv', index=False); print('vpt rows', len(V), V.tap.iloc[0])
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
