"""Batch version of gaia_q for the remaining stars: DR2->DR3 via gaiadr3.dr2_neighbourhood (closest match,
smallest |magnitude difference|), gaia_source columns by batched source_id lists, then the per-star EB cone query.
Same output format as gaia_q.py (lccache.gaia_for_tic was too slow here: its cache-size check walks the shared folder on every write)."""
import sys, json, numpy as np, pandas as pd
sys.path.insert(0, '/mnt/project-files/shared-data'); import lccache as lc
from concurrent.futures import ThreadPoolExecutor
from gaia_q import tap, KEEP
tics = list(pd.read_csv(sys.argv[1]).tic)
ti = lc.tic_info(tics).set_index('ID')
dr2 = {int(t): int(ti.loc[t, 'GAIA']) for t in tics if t in ti.index and ti.loc[t, 'GAIA'] == ti.loc[t, 'GAIA'] and str(ti.loc[t, 'GAIA']).strip() not in ('', 'nan')}
cols = ','.join('g.' + k for k in KEEP if not k.startswith('_'))
rows = []
ids = list(dr2.values())
for i in range(0, len(ids), 300):
    q = (f"SELECT n.dr2_source_id, n.angular_distance, n.magnitude_difference, {cols} FROM gaiadr3.dr2_neighbourhood AS n "
         f"JOIN gaiadr3.gaia_source AS g ON n.dr3_source_id = g.source_id WHERE n.dr2_source_id IN ({','.join(map(str, ids[i:i+300]))})")
    rows.append(tap(q)); print(i, flush=True)
R = pd.concat(rows)
R['_rank'] = R.angular_distance + 100 * R.magnitude_difference.abs()
best = R.sort_values('_rank').drop_duplicates('dr2_source_id').set_index('dr2_source_id')
def one(tic):
    o = dict(tic=int(tic))
    d = dr2.get(int(tic))
    if d is None or d not in best.index: o['gaia_err'] = 'no DR2->DR3 match'; return o
    g = best.loc[d]
    o.update({k: (g[k].item() if hasattr(g[k], 'item') else g[k]) for k in KEEP if not k.startswith('_')}); o['_match'] = 'dr2_neighbourhood_batch'
    try:
        q = (f"SELECT e.source_id, e.frequency, e.global_ranking, e.model_type, g.phot_g_mean_mag, "
             f"DISTANCE(POINT('ICRS',g.ra,g.dec), POINT('ICRS',{g['ra']},{g['dec']}))*3600 AS sep "
             f"FROM gaiadr3.vari_eclipsing_binary AS e JOIN gaiadr3.gaia_source AS g ON e.source_id=g.source_id "
             f"WHERE CONTAINS(POINT('ICRS',g.ra,g.dec), CIRCLE('ICRS',{g['ra']},{g['dec']},{120/3600}))=1")
        o['eb'] = tap(q).to_dict('records')
    except Exception as e:
        o['eb_err'] = repr(e)[:150]
    return o
with open(sys.argv[2], 'w') as fo, ThreadPoolExecutor(8) as ex:
    for i, o in enumerate(ex.map(one, tics)):
        fo.write(json.dumps(o, default=lambda x: None if x != x else (x.item() if hasattr(x, 'item') else str(x))) + '\n')
        if i % 100 == 0: print('eb', i, flush=True)
