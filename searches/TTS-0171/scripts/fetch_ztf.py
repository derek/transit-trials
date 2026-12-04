"""Fetch ZTF light curves (g, r, i) from IRSA's light-curve API for every star in data/stars.csv with Dec > -30.5 deg
(ZTF does not observe further south). Nearest object per band within 3 arcsec of the TIC position (J2000 position, no
proper-motion correction: high-proper-motion stars can be missed and are reported as 'no_match').
Writes data/ztf/<tic>.csv (band, mjd, mag, magerr) and data/ztf_status.csv."""
import io, os, sys, time
from concurrent.futures import ThreadPoolExecutor
import numpy as np, pandas as pd, requests
D = '/home/user/transit-trials/searches/TTS-0171/data/'
os.makedirs(D + 'ztf', exist_ok=True)
URL = 'https://irsa.ipac.caltech.edu/cgi-bin/ZTF/nph_light_curves'
S = pd.read_csv(D + 'stars.csv').drop_duplicates('tic')
def one(r):
    out = dict(tic=int(r.tic), status='', n_g=0, n_r=0, n_i=0, err='')
    if r.dec < -30.5: out['status'] = 'no_coverage (Dec below -30.5)'; return out
    txt = None
    for t in range(4):
        try:
            x = requests.get(URL, params=dict(POS='CIRCLE %.6f %.6f %.6f' % (r.ra, r.dec, 3 / 3600), FORMAT='csv', BAD_CATFLAGS_MASK=32768), timeout=180)
            if x.status_code == 200: txt = x.text; break
            out['err'] = 'HTTP %d' % x.status_code
        except Exception as e: out['err'] = type(e).__name__
        time.sleep(3 * (t + 1))
    if txt is None: out['status'] = 'unmeasured: ZTF service ' + out['err']; return out
    d = pd.read_csv(io.StringIO(txt))
    if not len(d): out['status'] = 'no_match'; return out
    d['sep'] = np.hypot((d.ra - r.ra) * np.cos(np.radians(r.dec)), d.dec - r.dec) * 3600
    keep = []
    for fc, g in d.groupby('filtercode'):
        near = g.groupby('oid').sep.median().idxmin(); keep.append(g[g.oid == near])
    d = pd.concat(keep); d['band'] = d.filtercode.str[1]
    d[['band', 'mjd', 'mag', 'magerr']].to_csv(D + 'ztf/%d.csv' % r.tic, index=False)
    for b in 'gri': out['n_' + b] = int((d.band == b).sum())
    out['status'] = 'ok'; return out
with ThreadPoolExecutor(4) as ex: res = list(ex.map(one, [r for r in S.itertuples()]))
R = pd.DataFrame(res); R.to_csv(D + 'ztf_status.csv', index=False); print(R.status.value_counts())
