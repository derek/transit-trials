"""TTS-0257 s08: TIC ids for the two stars (MAST cone with the Gaia position moved back to J2000 by proper motion; VizieR Harvard IV/39/tic82 as fallback)."""
import json, numpy as np, warnings; warnings.filterwarnings('ignore')
rows = json.load(open('data/rows.json'))['gaia_source']; out = {}
for r in rows:
    ra, dec, pmra, pmdec = (float(r[k]) for k in ('ra', 'dec', 'pmra', 'pmdec')); dt = -17.5
    dec0 = dec + pmdec*dt/3.6e6; ra0 = ra + pmra*dt/3.6e6/np.cos(np.radians(dec)); res = None; src = None
    try:
        from astroquery.mast import Catalogs; import astropy.units as u; from astropy.coordinates import SkyCoord
        t = Catalogs.query_region(SkyCoord(ra0, dec0, unit='deg'), radius=10*u.arcsec, catalog='TIC').to_pandas(); src = 'MAST TIC'
        t = t[t.objType == 'STAR']; t = t.assign(sep=3600*np.hypot((t.ra-ra0)*np.cos(np.radians(dec0)), t.dec-dec0)).sort_values('sep')
        res = [dict(tic=int(x.ID), sep=float(x.sep), Tmag=float(x.Tmag), Gaiamag=float(x.GAIAmag), Teff=float(x.Teff), rad=float(x.rad), mass=float(x.mass), GAIA=str(x.GAIA)) for x in t.head(4).itertuples()]
    except Exception as e:
        src = f'MAST failed ({str(e)[:80]}); VizieR Harvard IV/39/tic82'
        import requests, io, pandas as pd
        q = requests.get('https://vizier.cfa.harvard.edu/viz-bin/asu-tsv', params={'-source': 'IV/39/tic82', '-c': f'{ra0} {dec0}', '-c.rs': 10, '-out': 'TIC,RAJ2000,DEJ2000,Tmag,GAIA,Teff,Rad,Mass,GAIAmag', '-out.max': 10}, timeout=120)
        res = q.text[-1500:]
    out[r['source_id']] = dict(source=src, rows=res); print(r['source_id'], src, res)
json.dump(out, open('data/tic.json', 'w'), indent=1)
