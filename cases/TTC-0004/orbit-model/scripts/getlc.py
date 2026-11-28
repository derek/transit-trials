"""Fetch every TESS light curve of TIC 167208380 (Jitter) through lccache, routing archive.stsci.edu
URLs via the MAST download API (archive.stsci.edu resets connections from cloud sessions, 28 Nov 2026)."""
import os
import sys, pickle, numpy as np
sys.path.insert(0, os.environ.get('LCCACHE_DIR', '/mnt/project-files/shared-data'))   # or the repo's tools/ folder
import lccache as lc
_u = lc.lc_url
def via_api(tic, source, sector):
    u = _u(tic, source, sector)
    if not u: return u
    u = u.replace('https://archive.stsci.edu/hlsps/', 'https://mast.stsci.edu/api/v0.1/Download/file?uri=mast:HLSP/')
    if 'archive.stsci.edu/missions/tess/tid/' in u:
        u = 'https://mast.stsci.edu/api/v0.1/Download/file?uri=mast:TESS/product/' + u.rsplit('/', 1)[1]
    return u
lc.lc_url = via_api
TIC = 167208380
out = {}
for src in ['spoc2min', 'tess-spoc', 'qlp']:
    try:
        d = lc.lightcurve(TIC, src)
        out[src] = d
        print(src, 'sectors', sorted(set(np.asarray(d['sector']).tolist())) if 'sector' in d else d.keys(), flush=True)
    except Exception as e:
        print(src, 'ERR', repr(e)[:300], flush=True)
pickle.dump(out, open(os.environ.get('JIT_WORK', 'work') + '/lc_all.pkl', 'wb'))
