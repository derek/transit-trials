"""Fetch Gaia DR4 epoch photometry (G, BP, RP) for every star in data/stars.csv, from ESA's bulk Parquet files
(cdn.gea.esac.esa.int/Gaia/gdr4/Photometry/EpochPhotometry; the DataLink service answered 500 on 4 Dec 2026).
DR4 source id: lccache.gaia_dr4_for_tic (TAP, with its own mirror list). Writes data/gaia/<tic>.csv and data/gaia_status.csv."""
import sys, os, csv, json, threading
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, '/mnt/project-files/shared-data'); sys.path.insert(0, os.path.dirname(__file__))
import numpy as np, pandas as pd, lccache as lc, rr
D = '/home/user/transit-trials/searches/TTS-0170/data/'
os.makedirs(D + 'gaia', exist_ok=True)
B = '0123456789AB'
files = [l.split('\t')[0][2:] for l in open('/tmp/w/sizes.txt') if 'parquet' in l]
reg = {}
for f in files: reg.setdefault(f.split('region=')[1].split('/')[0], []).append(f)
S = pd.read_csv(D + 'stars.csv')
tics = sorted(set(S.tic))
def one(tic):
    out = dict(tic=tic, dr4_id='', match='', status='', n_epochs=0, err='')
    try:
        r = lc.gaia_dr4_for_tic(tic, missing='none') if False else lc.gaia_dr4_for_tic(tic)
        out['match'] = r.get('_dr4_match'); sid = r.get('_dr4_source_id')
        if out['match'] in ('ambiguous', 'none') or not sid:
            out['status'] = 'unmeasured: DR4 match ' + str(out['match']); return out
        sid = int(sid); out['dr4_id'] = sid
        hp = sid >> 35; s = B[hp >> 24] + ''.join(str((hp >> 2 * (12 - k)) & 3) for k in range(1, 13))
        m = [x for x in reg if s.startswith(x)]
        if len(m) != 1: out['status'] = 'unmeasured: no bulk region'; return out
        got = []
        for f in reg[m[0]]:
            t, sch, n, ng, nw = rr.rows('Photometry/EpochPhotometry/' + f, [sid])
            if t is not None: got.append(t.to_pandas())
        if not got: out['status'] = 'no_epoch_photometry'; return out     # DR4 has epoch photometry for only some sources
        g = pd.concat(got)
        rows = []
        for b in ('g', 'bp', 'rp'):
            tt = g[b + '_obs_time'].astype(float); ff = g[b + '_flux'].astype(float); ee = g[b + '_flux_error'].astype(float)
            ok = np.isfinite(tt) & np.isfinite(ff) & np.isfinite(ee) & (ee > 0)
            rows.append(pd.DataFrame(dict(band=b.upper(), time=tt[ok], flux=ff[ok], err=ee[ok])))
        pd.concat(rows).to_csv(D + 'gaia/%d.csv' % tic, index=False)
        out['status'] = 'ok'; out['n_epochs'] = len(g)
    except Exception as e:
        out['status'] = 'unmeasured: ' + type(e).__name__; out['err'] = str(e)[:200]
    return out
with ThreadPoolExecutor(8) as ex: res = list(ex.map(one, tics))
pd.DataFrame(res).to_csv(D + 'gaia_status.csv', index=False)
print(pd.DataFrame(res).status.value_counts())
