import pandas as pd, rr, sys, pyarrow as pa
from concurrent.futures import ThreadPoolExecutor
L = pd.read_csv('apxp_loc.csv', dtype=str)
L = L.assign(files=L.files.str.split(';')).explode('files')
def job(f):
    sids = [int(s) for s in L[L.files == f].sid]
    t, sch, n, ng, nw = rr.rows('Astrophysical_parameters/ApXp/' + f, sids)
    print(f, len(sids), 'found', 0 if t is None else t.num_rows, f'{n/1e6:.1f} MB', flush=True)
    return t
with ThreadPoolExecutor(6) as ex: ts = [t for t in ex.map(job, sorted(L.files.unique())) if t is not None]
T = pa.concat_tables(ts, promote_options='default').to_pandas(); T['source_id'] = T.source_id.astype(str)
T.to_csv('dr4_ap_xp.csv', index=False); print('rows', len(T), 'of', L.sid.nunique())
