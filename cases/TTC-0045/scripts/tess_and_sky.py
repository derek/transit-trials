"""Will TESS point at TIC 144818726 around the predicted dips, and where on Earth is the star up at night for the
first one? Writes data/tess_and_sky.json. Needs tess-point and astropy; no network.
Run: python3 cases/TTC-0045/scripts/tess_and_sky.py"""
import json, os, importlib.metadata as md
import numpy as np
import tess_stars2px as tp
from astropy.time import Time
from astropy.coordinates import SkyCoord, EarthLocation, AltAz, get_sun
import astropy.units as u

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LEAD = os.path.join(HERE, '..', '..', 'searches', 'TTS-0229', 'data', 'lead_144818726')
pred = json.load(open(os.path.join(LEAD, 'predict_144818726.json')))
RA, DEC = 131.26781, -48.20107

sp = tp.TESS_Spacecraft_Pointing_Data
r = tp.tess_stars2px_function_entry(144818726, RA, DEC)
on_chip = sorted(int(s) for s in r[3] if s > 0)
table = sorted((float(m), int(s)) for s, m in zip(sp.sectors, sp.midtimes) if s < 1000)
out = {'tool': 'tess-point ' + md.version('tess-point'), 'star_on_a_tess_chip_in_sectors': on_chip,
       'pointing_table_last_sector': table[-1][1], 'pointing_table_last_mid_jd': table[-1][0], 'dips': []}
for n in pred['next']:
    jd = n['btjd'] + 2457000.0
    near = min(table, key=lambda x: abs(x[0] - jd))
    out['dips'].append({'turn': n['turn'], 'mid_utc': n['mid_utc'], 'nearest_sector': near[1],
                        'days_from_that_sector_mid': round(jd - near[0], 1), 'star_on_chip_then': near[1] in on_chip})

c = SkyCoord(RA * u.deg, DEC * u.deg)
t0 = Time(pred['next'][0]['mid_utc'])
sites = {'Sutherland, South Africa': (20.81, -32.38, 1800), 'Windhoek area, Namibia': (16.5, -23.27, 1800),
         'Cerro Tololo, Chile': (-70.8, -30.17, 2200), 'Reunion': (55.5, -21.1, 1000),
         'Siding Spring, Australia': (149.07, -31.27, 1100), 'La Palma, Canary Islands': (-17.9, 28.76, 2400)}
steps = {'window_start': -(2.0 + 2.1), 'mid_minus_2h': -2.0, 'mid': 0.0, 'mid_plus_2h': 2.0, 'window_end': 2.0 + 2.1}
out['first_dip_sky'] = {'note': 'altitude of the star and of the Sun in degrees; window = mid-time +- 2.0 h '
                        'uncertainty +- half of the 4.2 h dip', 'sites': {}}
for name, (lo, la, h) in sites.items():
    loc = EarthLocation(lon=lo * u.deg, lat=la * u.deg, height=h * u.m)
    row = {}
    for k, dt in steps.items():
        t = t0 + dt * u.hour
        f = AltAz(obstime=t, location=loc)
        row[k] = {'utc': t.iso[:16], 'star_alt': round(float(c.transform_to(f).alt.deg)),
                  'sun_alt': round(float(get_sun(t).transform_to(f).alt.deg))}
    out['first_dip_sky']['sites'][name] = row
json.dump(out, open(os.path.join(HERE, 'data', 'tess_and_sky.json'), 'w'), indent=1)
print(json.dumps({k: out[k] for k in ('tool', 'star_on_a_tess_chip_in_sectors', 'pointing_table_last_sector', 'dips')}, indent=1))
