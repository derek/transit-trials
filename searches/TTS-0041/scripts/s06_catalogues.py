"""Cheap catalogue look-ups for every unlisted star: VSX variables within 2', Gaia DR3 eclipsing-binary
catalogue within 2', TOIs on neighbouring stars within 2' (TOI list RA/Dec), Gaia RUWE + non-single-star flag.
   python3 scripts/s06_catalogues.py -> data/catalogues.csv"""
import sys, json
sys.path.insert(0, '/mnt/project-files/shared-data')
import numpy as np, pandas as pd, lccache as lc
U = pd.read_csv('data/unlisted.csv')
toi = lc.toi_table()
rac = [c for c in toi.columns if c.lower().startswith('ra')][0]; dec = [c for c in toi.columns if c.lower().startswith('dec')][0]
from astropy.coordinates import SkyCoord
import astropy.units as u
tc = SkyCoord(toi[rac], toi[dec], unit=(u.hourangle, u.deg)) if isinstance(toi[rac].iloc[0], str) else SkyCoord(toi[rac].values * u.deg, toi[dec].values * u.deg)
rows = []
for r in U.itertuples():
    o = dict(tic=r.ID, source_id=r.source_id, ruwe=r.ruwe)
    c = SkyCoord(r.ra * u.deg, r.dec * u.deg)
    sep = c.separation(tc).arcsec
    near = toi[sep < 120]
    o['toi_within_2arcmin'] = ';'.join(f"TOI {a} (TIC {b}, {s:.0f}\", P={p:.4f}, {disp})" for a, b, s, p, disp in
                                       zip(near['TOI'], near['TIC ID'], sep[sep < 120], near['Period (days)'], near['TFOPWG Disposition']))
    for name, fn in (('vsx', lc.vsx_cone), ('gaia_eb', lc.gaia_eb_cone)):
        try:
            v = fn(None, r.ra, r.dec, radius_arcsec=120)
            if name == 'vsx':
                o['vsx'] = ';'.join(f"{n} {t} P={p} ({s:.0f}\")" for n, t, p, s in zip(v.get('Name', v.iloc[:, 0]), v.get('Type', ''), v.get('Period', ''), v.get('sep_arcsec', np.zeros(len(v))))) if len(v) else ''
            else:
                o['gaia_eb'] = ';'.join(f"{sid} P={1/f:.4f}d ({s:.0f}\")" for sid, f, s in zip(v['source_id'], v['frequency'], v['sep_arcsec'])) if len(v) else ''
        except Exception as e:
            o[name] = 'unmeasured: ' + str(e)[:80]
    rows.append(o)
d = pd.DataFrame(rows); d.to_csv('data/catalogues.csv', index=False)
pd.set_option('display.width', 250); pd.set_option('display.max_colwidth', 90)
print(d.to_string())
