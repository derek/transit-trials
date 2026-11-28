"""TIC v8.2 rows (Tmag <= 17) in 0.5-deg MAST cones tiling both CVZ tier-1 patches (hex grid, 0.8 deg
spacing, in the tangent plane at each ecliptic pole). One parquet per cone; failed cones logged, never
treated as empty."""
import sys, os, time, numpy as np, pandas as pd, concurrent.futures as cf
from astroquery.mast import Catalogs
OUT = sys.argv[1]
POLES = {'ncvz': (270.0, 66.560708, 6.0), 'scvz': (90.0, -66.560708, 5.0)}
COLS = ['ID', 'ra', 'dec', 'Tmag', 'GAIA', 'GAIAmag', 'objType', 'disposition', 'duplicate_id', 'pmRA', 'pmDEC']
def centres():
    out = []
    for name, (ra0, dec0, rad) in POLES.items():
        a0, d0 = np.radians(ra0), np.radians(dec0); step = 0.8; R = rad + 0.5
        for j, y in enumerate(np.arange(-R, R + 1e-9, step * np.sqrt(3) / 2)):
            for x in np.arange(-R, R + 1e-9, step) + (step / 2 if j % 2 else 0):
                if np.hypot(x, y) > rad + 0.45: continue
                xi, eta = np.radians(x), np.radians(y)   # gnomonic inverse
                rho = np.hypot(xi, eta); c = np.arctan(rho)
                dec = np.arcsin(np.cos(c) * np.sin(d0) + (eta * np.sin(c) * np.cos(d0) / rho if rho else 0))
                ra = a0 + np.arctan2(xi * np.sin(c), rho * np.cos(d0) * np.cos(c) - eta * np.sin(d0) * np.sin(c))
                out.append((name, round(np.degrees(ra) % 360, 5), round(np.degrees(dec), 5)))
    return out
def one(c):
    name, ra, dec = c; p = f'{OUT}/{name}_{ra:.4f}_{dec:+.4f}.parquet'
    if os.path.exists(p): return c, 'have'
    err = ''
    for k in range(4):
        try:
            t = Catalogs.query_criteria(coordinates=f'{ra} {dec}', radius=0.5, catalog='Tic', Tmag=[-5, 17]).to_pandas()
            t = t[[x for x in COLS if x in t.columns]]
            t.to_parquet(p + '.tmp'); os.rename(p + '.tmp', p); return c, f'ok {len(t)}'
        except Exception as e: err = str(e)[:80]; time.sleep(3 * (k + 1))
    return c, 'FAIL ' + err
if __name__ == '__main__':
    cs = centres(); print(len(cs), 'cones', flush=True)
    with cf.ThreadPoolExecutor(6) as ex:
        for c, st in ex.map(one, cs[::-1] if "--reverse" in sys.argv else cs): print(*c, st, flush=True)
