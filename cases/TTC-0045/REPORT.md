# TTC-0045 Encore: TIC 144818726

**Result: an Unconfirmed signal, and not a planet. This Sun-like star dimmed by 0.95% for 4.2 hours in TESS (1 March
2021) and by the same amount in Gaia's own brightness readings 17 orbits earlier (5 September 2017). The spacing,
75.812 days, equals the period at which Gaia sees the star wobble. The companion is about as wide as Jupiter and weighs
roughly 65 to 100 Jupiter masses: a brown dwarf or one of the smallest stars. The next dip is forecast for 5 January
2027, 01:52 UTC (4 January, 5:52 PM Pacific), give or take 2 hours. TESS will not be looking.**

Found and tested in search [TTS-0229](../../searches/TTS-0229/README.md), which holds every script and number. This
page is the short version.

## The star
TIC 144818726 = Gaia DR4 5329080079547582336 = TYC 8155-1988-1, in Vela (RA 131.268, Dec -48.201). Sun-like (6,133 K,
1.07 solar radii in TIC 8.2), Gaia G 10.6, 167 parsecs (about 545 light-years) away.

## What was seen
| | |
| --- | --- |
| TESS dip (sector 36, 10-minute data) | mid-time BTJD 2287.8551 ± 0.0005; 0.946 ± 0.014% deep; 4.20 ± 0.06 hours; flat bottom 3.4 hours |
| Gaia dip (DR4 epoch photometry) | 2 of 88 readings low: BTJD 999.021 and 999.095, by 1.02% and 0.81%; the rest scatter by 0.10% |
| Spacing | 1,288.8 days = 17 x 75.8116 ± 0.0030 days |
| Gaia's wobble period | 75.68 ± 0.16 days (catalogue); 75.80 ± 0.09 days (our fit of Gaia's per-pass positions) |
| Companion size | about 1.0 Jupiter radius |
| Companion mass (from the wobble) | 63 Jupiter masses in Gaia's catalogue (circular); 67 to 99 in our fits |

![The TESS dip](figures/tess_dip.png)
![Gaia's readings](figures/gaia_dip.png)

## Why it is only an Unconfirmed signal
- TESS has one dip. At every other time the 75.81-day rhythm predicts, TESS was not looking, the time fell in a data
  gap (sector 8), or the star sat just off the imaging area (sectors 61 and 89).
- The period was worked out from the two dips, so nothing has tested it yet.
- The dip is half as long as a circular orbit would give. A stretched orbit (eccentricity above 0.62) explains it and
  fits Gaia's positions better than a circle, but Gaia's catalogue holds the orbit circular and our fit pins the
  stretch loosely.
- Timing test: 10% of 150 made-up dip dates fit Gaia's positions as well as the real one (p = 0.10).
- DIPLO's pixel test is not measured (a G = 16.85 star 1.35 arcseconds away cannot be separated; it is too faint to
  cause the dip, and Gaia saw the dip on the target).

When in doubt, downgrade.

## The forecast (written 7 December 2026, before the date)
| Turn | Mid-dip, UTC | Mid-dip, Pacific | Give or take |
| --- | --- | --- | --- |
| 28 | 5 Jan 2027 01:52 | 4 Jan 2027 5:52 PM | 2.0 h |
| 29 | 21 Mar 2027 21:19 | 21 Mar 2027 2:19 PM | 2.1 h |
| 30 | 5 Jun 2027 16:52 | 5 Jun 2027 9:52 AM | 2.1 h |
| 31 | 20 Aug 2027 12:24 | 20 Aug 2027 5:24 AM | 2.2 h |
| 32 | 4 Nov 2027 07:51 | 4 Nov 2027 12:51 AM | 2.3 h |
| 33 | 19 Jan 2028 03:15 | 18 Jan 2028 7:15 PM | 2.4 h |

Each dip should be about 0.95% deep and last 4.2 hours. A dip on schedule confirms the rhythm. Clear data over a whole
window with no dip rules this reading out. Partial coverage with no dip is not measured.

**Will TESS see it? No.** The pointing table in tess-point 0.9.5 (sectors up to 134, late 2028) puts the star on a
camera only in sectors 8, 9, 35, 36, 62 and 63, all in the past. Sector 112 is under way on 5 January 2027 but the star
is not on any of its chips, and the same holds for the five dips after it (`data/tess_and_sky.json`,
`scripts/tess_and_sky.py`). Planned pointings can change, so this is re-checked under queue item Q-0112.

**From the ground, 5 January 2027.** The window with margins runs from about 21:45 UTC on the 4th to 06:00 UTC on the
5th. At Sutherland (South Africa) the star is 56 to 73 degrees up in a dark sky until mid-dip and dawn comes about two
hours after it. At Cerro Tololo (Chile) the sky gets dark about an hour and a half before mid-dip and the star climbs
from 35 to 71 degrees through the end of the window. So southern Africa covers the first half and Chile the second;
no single site sees all of it. A 1% dip on a magnitude 10.6 star is within reach of a 20-30 cm telescope.

Whether to ask an observer is the project lead's decision; nothing has been sent outside the project.

## Not measured
The pixel test's verdict; odd against even (one TESS dip); TRICERATOPS (it scores planets, and this is too heavy to be
one); whether the 1.35-arcsecond neighbour moves with the star; ground-survey light curves; a joint fit of the dips and
Gaia's positions; Gaia DR4's per-visit speeds against the orbit.

## Earlier work on this star
Five papers hold the star in a table (`literature/literature_lookup.json`, 7 Dec 2026): a colour calibration (2018), an
open-cluster study (2018), a list of candidate binaries from colours (Medan & Lepine 2023, which the close neighbour or
the companion could explain), PLATO yield estimates (2024) and the unvetted target list of the TESS Ten Thousand
project (2025). None reports dips or an orbit. Nothing found is never proof that a find is new.
