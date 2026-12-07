"""Period from the two dips and the next predicted dips, with dates. The TESS dip mid-time comes from s14; the Gaia dip has only
two brightness points (both inside the dip), so its mid-time is only known to lie where a 4.2 h dip contains both points: that
range sets hard limits on the period. Times are converted from barycentric (BTJD, TDB) to UTC at the Earth.
   python s15_predict.py shape.json gaia_epoch_photometry.csv RA DEC NTURNS_GAIA out.json"""
import sys, json, numpy as np, pandas as pd
from astropy.time import Time
from astropy.coordinates import SkyCoord, EarthLocation
import astropy.units as u
sh = json.load(open(sys.argv[1])); ep = pd.read_csv(sys.argv[2]); c = SkyCoord(float(sys.argv[3]), float(sys.argv[4]), unit='deg'); N = int(sys.argv[5])
tc, half = sh['tc_btjd'], sh['t14_h'] / 48
low = ep[ep.g_ppt < -6].btjd.values
lo, hi = low.max() - half, low.min() + half                    # the Gaia dip's mid-time lies in [lo, hi]
P = (tc - (lo + hi) / 2) / N; dP = (hi - lo) / 2 / N
geo = EarthLocation.from_geocentric(0, 0, 0, unit=u.m)


def utc(btjd):
    t = Time(btjd + 2457000.0, format='jd', scale='tdb')
    for _ in range(2):
        t = Time(btjd + 2457000.0, format='jd', scale='tdb') - Time(t.jd, format='jd', scale='tdb', location=geo).light_travel_time(c)
    return t.utc


now = Time('2026-12-07T00:00:00', scale='utc'); rows = []
n = int(np.ceil(((now.tdb.jd - 2457000.0) - tc) / P))
for k in range(n, n + 6):
    t = tc + k * P; m = utc(t); err_h = k * dP * 24
    rows.append(dict(turn=k, btjd=round(t, 3), mid_utc=m.strftime('%Y-%m-%d %H:%M'), mid_pacific=(m - 8 * u.hour).strftime('%Y-%m-%d %H:%M') + ' PST (UTC-8; add 1 h in summer time)',
                     plus_minus_h=round(err_h, 1), dip_lasts_h=round(sh['t14_h'], 1)))
out = dict(tess_mid_btjd=tc, gaia_low_points_btjd=low.tolist(), gaia_mid_range_btjd=[lo, hi], turns_between=N, period_d=P, period_half_range_d=dP, next=rows)
json.dump(out, open(sys.argv[6], 'w'), indent=1); print(json.dumps(out, indent=1))
