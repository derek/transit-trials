"""Predict TIC 38699429.01 transits observable from the ground.

Ephemeris: paper/data/tfit.json (BTJD = BJD_TDB - 2457000). Coordinates: Gaia DR3 4676612253064169344
via lc.gaia_for_tic, propagated to 2027.0 with its proper motion. A transit counts as observable from a
site when the whole transit plus one hour before and after (about 3.4 h) is in astronomical darkness
(Sun below -12 deg, nautical twilight end) with the star above 30 deg altitude.
Usage: python3 scripts/transit_windows.py  (writes transit_windows.md next to REPORT.md)
"""
import json, os, numpy as np
from astropy.utils import iers
iers.conf.auto_download = False
from astropy.time import Time
from astropy.coordinates import SkyCoord, EarthLocation, AltAz, get_sun, get_body
import astropy.units as u

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
fit = json.load(open(os.path.join(HERE, 'paper/data/tfit.json')))
t0, t0lo, t0hi = fit['t0']; P, Plo, Phi = fit['P']
sig_t0, sig_P = (t0hi - t0lo) / 2, (Phi - Plo) / 2
DUR_H, PAD_H = 1.43, 1.0                      # dip length (paper/data/tfit.json via case.yaml); padding each side
# Gaia DR3 4676612253064169344 (epoch 2016.0), from lc.gaia_for_tic(38699429) on 2026-11-26
PM = dict(ra=66.18978863407786, dec=-62.008455054461145, pmra=159.63981971668835, pmdec=15.866514587608645,
          parallax=17.417658899529695)
SITES = {   # public observatory sites, used only as representative Southern Hemisphere locations
    'Chile (El Sauce, Rio Hurtado)': (-30.47, -70.76, 780),
    'South Africa (Sutherland)': (-32.38, 20.81, 1798),
    'Australia (Siding Spring)': (-31.27, 149.06, 1165),
    'New Zealand (Mt John)': (-43.99, 170.46, 1029),
}
START, END = Time('2026-12-01'), Time('2028-01-01')

def star(pm):
    c = SkyCoord(ra=pm['ra'] * u.deg, dec=pm['dec'] * u.deg, pm_ra_cosdec=pm['pmra'] * u.mas / u.yr,
                 pm_dec=pm['pmdec'] * u.mas / u.yr, distance=1000 / pm['parallax'] * u.pc, obstime=Time('J2016.0'))
    return c.apply_space_motion(new_obstime=Time('J2027.0'))

def main(pad_h=PAD_H, min_alt=30):
    target = star(PM)
    n0 = int(np.ceil((START.jd - 2457000 - t0) / P)); n1 = int((END.jd - 2457000 - t0) / P)
    rows = []
    for n in range(n0, n1 + 1):
        tmid = t0 + n * P
        sig_min = np.hypot(sig_t0, n * sig_P) * 1440
        half = (DUR_H / 2 + pad_h) / 24
        ts = Time(np.linspace(tmid - half, tmid + half, 15) + 2457000, format='jd', scale='tdb')
        for name, (lat, lon, h) in SITES.items():
            loc = EarthLocation(lat=lat * u.deg, lon=lon * u.deg, height=h * u.m)
            fr = AltAz(obstime=ts, location=loc)
            alt = target.transform_to(fr).alt.deg
            sun = get_sun(ts).transform_to(fr).alt.deg
            if alt.min() > min_alt and sun.max() < -12:
                fr7 = AltAz(obstime=ts[7], location=loc)
                moon = get_body('moon', ts[7], loc).transform_to(fr7)
                sep = moon.separation(target.transform_to(fr7)).deg
                sunc = get_sun(ts[7])
                illum = (1 - np.cos(np.deg2rad(moon.separation(sunc).deg))) / 2
                rows.append(dict(pad=pad_h, n=n, tmid=Time(tmid + 2457000, format='jd', scale='tdb').utc.iso[:16], site=name,
                                 alt_min=alt.min(), sig=sig_min, moon=illum, moon_sep=sep))
    return rows

if __name__ == '__main__':
    import warnings; warnings.filterwarnings('ignore')
    full = main(); keys = {(r['n'], r['site']) for r in full}
    short = [r for r in main(pad_h=0.25, min_alt=25) if (r['n'], r['site']) not in keys]
    out = ["# When TIC 38699429.01 can be watched from the ground",
           "",
           "Made by `scripts/transit_windows.py` from the fitted timing in `paper/data/tfit.json`. "
           "A transit is listed for a site when the whole dip (1.43 h) plus an hour before and after is in full darkness "
           "(Sun below −12°) with the star more than 30° above the horizon. Times are UTC mid-transit. "
           "The timing is known to within a few minutes (column ±).",
           "",
           "The star is faint (TESS magnitude 15.3) and red, so an observer needs a red or near-infrared filter. "
           "A 0.6 to 1 m telescope suits it; a well-equipped 0.35 to 0.4 m amateur telescope at a dark site may catch the 3% dip. "
           "It sits at declination −62°, so only Southern Hemisphere sites are listed. The sites are examples; "
           "any site at similar latitude sees similar windows on the same dates.",
           "",
           "Nobody has been asked to observe it. Contacting an observer needs Derek's go-ahead.",
           "",
           "| Mid-transit (UTC) | Site | Lowest altitude | Timing ± (min) | Moon lit | Moon distance |",
           "|---|---|---|---|---|---|"]
    def table(rows):
        for r in rows:
            out.append(f"| {r['tmid']} | {r['site']} | {r['alt_min']:.0f}° | {r['sig']:.0f} | {r['moon']*100:.0f}% | {r['moon_sep']:.0f}° |")
        if not rows:
            out.append("| none | | | | | |")
    table(full)
    out += ["", f"{len(full)} transit-site pairs with full coverage between {START.iso[:10]} and {END.iso[:10]}.", "",
            "## Tighter windows",
            "",
            "These also work, with less margin: the dip plus 15 minutes either side in darkness, star above 25°. "
            "They give a usable but shorter baseline before and after the dip.",
            "",
            "| Mid-transit (UTC) | Site | Lowest altitude | Timing ± (min) | Moon lit | Moon distance |",
            "|---|---|---|---|---|---|"]
    table(short)
    out += ["", "From these latitudes the star never sets, so the limit is darkness and height above the horizon, which suit transits best from about October to January."]
    rows = full + short
    open(os.path.join(HERE, 'transit_windows.md'), 'w').write("\n".join(out) + "\n")
    print("\n".join(out[-len(rows) - 3:]))
