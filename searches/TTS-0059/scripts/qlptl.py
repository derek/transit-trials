"""Download MIT QLP per-sector target lists (MAST HLSP, target_lists/sNNNN.csv) in 8 MB ranges
(the proxy resets some whole-file transfers), keep only stars within 6.3 deg of either ecliptic pole."""
import requests, time, io, os, sys, numpy as np, pandas as pd, concurrent.futures as cf
OUT = sys.argv[1]
U = 'https://archive.stsci.edu/hlsps/qlp/target_lists/s%04d.csv'
POLES = {'ncvz': (270.0, 66.560708), 'scvz': (90.0, -66.560708)}
def ang(ra, dec, ra0, dec0):
    r, d, r0, d0 = map(np.radians, (ra, dec, ra0, dec0))
    c = np.sin(d)*np.sin(d0) + np.cos(d)*np.cos(d0)*np.cos(r-r0)
    return np.degrees(np.arccos(np.clip(c, -1, 1)))
def rng(u, a, b):
    for k in range(8):
        try:
            r = requests.get(u, headers={'Range': f'bytes={a}-{b}'}, timeout=60)
            if r.status_code in (200, 206): return r.content
            if r.status_code == 404: return None
        except Exception: pass
        time.sleep(1 + k)
    raise RuntimeError(f'range {a}-{b} failed 8 times')
def one(s):
    p = f'{OUT}/s{s:04d}.csv'
    if os.path.exists(p): return s, 'have'
    u = U % s
    for k in range(6):
        try:
            h = requests.head(u, timeout=60)
            break
        except Exception: time.sleep(2 + k)
    else: return s, 'FAIL head'
    if h.status_code == 404: return s, '404'
    n = int(h.headers['Content-Length']); step = 8_000_000
    try:
        buf = b''.join(rng(u, a, min(a+step, n)-1) for a in range(0, n, step))
    except Exception as e: return s, 'FAIL ' + str(e)[:60]
    if len(buf) != n: return s, f'FAIL size {len(buf)} != {n}'
    d = pd.read_csv(io.BytesIO(buf)); d.columns = ['tic', 'ra', 'dec']
    keep = []
    for name, (r0, d0) in POLES.items():
        m = ang(d.ra.values, d.dec.values, r0, d0) < 6.3
        if m.any(): keep.append(d[m].assign(patch=name))
    out = pd.concat(keep) if keep else d.iloc[:0].assign(patch='')
    out.assign(sector=s).to_csv(p + '.tmp', index=False); os.rename(p + '.tmp', p)
    return s, f'ok {len(d)} rows, {len(out)} near poles'
with cf.ThreadPoolExecutor(4) as ex:
    for s, st in ex.map(one, [int(x) for x in sys.argv[2].split(",")] if len(sys.argv) > 2 else range(1, 111)): print(s, st, flush=True)
