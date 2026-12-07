"""TIC v8.2 from VizieR (IV/39/tic82, Harvard copy first, Strasbourg second) because MAST's catalogue service
(api/v0/invoke, Mast.Catalogs.*) hung on 6 Dec 2026 05:45-06:00 UTC (no answer in 40 s, lccache waits 4 x 300 s).
Same release (TIC 8.2) as MAST. `patch()` replaces lccache.tic_info in this process only (nothing is written to the
shared cache), with MAST's column names for the fields DIPLO's data.star() reads."""
import numpy as np, sys
sys.path.insert(0, __file__.rsplit('/', 1)[0])
import helpers as H
MAP = dict(ID='TIC', ra='RAJ2000', dec='DEJ2000', Tmag='Tmag', Teff='Teff', logg='logg', rad='Rad', mass='Mass',
           Kmag='Kmag', e_Kmag='e_Kmag', contratio='Rcont', d='Dist', GAIAmag='Gmag', GAIA='GAIA', objType='S/G')
USED = set()
def _conv(x):
    o = {}
    for k, v in MAP.items():
        s = x.get(v, '')
        if k in ('ID', 'GAIA', 'objType'): o[k] = s or None
        else:
            try: o[k] = float(s)
            except ValueError: o[k] = None
    o['objType'] = 'STAR' if o['objType'] in (None, '0', 'STAR', 'star') else o['objType']
    return o
def cone(ra, dec, arcsec):
    rows, m = H.query('IV/39/tic82', {'-c': f'{ra:.6f} {dec:+.6f}', '-c.rs': arcsec, '-out.max': 50}); USED.add(m)
    return [_conv(x) for x in rows]
_cache = {}
def tic_info(tics):
    single = np.ndim(tics) == 0
    out = {}
    for t in ([tics] if single else list(tics)):
        t = int(t)
        if t not in _cache:
            rows, m = H.query('IV/39/tic82', {'TIC': str(t)}); USED.add(m)
            _cache[t] = _conv(rows[0]) if rows else {'_missing': True}
        out[t] = _cache[t]
    if single: return out[int(tics)]
    import pandas as pd
    return pd.DataFrame([dict(v, _tic=k) for k, v in out.items()])
def patch():
    import lccache
    lccache.tic_info = tic_info
