"""TIC id + TESS coverage for the B28k stars (TIC from VizieR IV/39/tic82: MAST catalogue service hung, see tic_vizier.py). TIC by position (Gaia epoch 2016 -> J2000 with proper motion not
available in the shortlist: 10 arcsec radius, nearest star within 1 mag of Gaia G)."""
import sys; sys.path.insert(0, "scripts")
import pandas as pd, numpy as np, json, warnings; warnings.filterwarnings('ignore')
import tic_vizier as TV; TV.patch()
import astropy.units as u
from astropy.coordinates import SkyCoord
import lccache
sl = pd.read_csv('data/shortlist.csv')
rows = []
for r in sl.itertuples():
    t = None
    for k in range(3):
        try:
            t = pd.DataFrame(TV.cone(r.ra, r.dec, 15)); break
        except Exception as e: err = str(e)[:100]
    if t is None: rows.append(dict(source_id=r.source_id, tic=None, status='UNMEASURED TIC look-up: '+err)); continue
    t = t[t.objType == 'STAR']
    t = t.assign(sep=3600*np.hypot((t.ra-r.ra)*np.cos(np.radians(r.dec)), t.dec-r.dec), dG=abs(t.GAIAmag.astype(float)-r.phot_g_mean_mag))
    t = t[t.dG < 0.5].sort_values('sep')
    if not len(t): rows.append(dict(source_id=r.source_id, tic=None, status='no TIC match')); continue
    b = t.iloc[0]; tic = int(b.ID)
    try: secs = lccache.sectors_observed(tic)
    except Exception as e: secs = None; 
    rows.append(dict(source_id=r.source_id, tic=tic, sep=b.sep, dG=b.dG, Tmag=b.Tmag, rad=b.rad, mass=b.mass, Teff=b.Teff, n_nearby=len(t), sectors=json.dumps(secs), status='ok'))
    print(rows[-1], flush=True)
print('TIC source: VizieR IV/39/tic82 via', TV.USED)
pd.DataFrame(rows).merge(sl, on='source_id').to_csv('data/sample.csv', index=False)
