# TTS-0229: Lonely dips on stars that Gaia sees wobble: does the dip fit Gaia's orbit, and when is the next one?

**Result: one lead, and it is not a planet. TIC 144818726 dimmed by 0.95% for 4.2 hours in TESS (March 2021), Gaia's own
brightness readings show the same 1% dimming 17 orbits earlier (September 2017), and the spacing of the two dips, 75.812
days, equals the period of the wobble Gaia measured for this star (75.68 +- 0.16 days). The object is about the size
of Jupiter and weighs roughly 65 to 100 Jupiter masses: a brown dwarf or one of the smallest stars. It is an Unconfirmed
signal until a third dip is seen: the next one is predicted for 5 January 2027, 01:52 UTC (4 January, 5:52 PM Pacific),
give or take 2 hours.** No other star among the 1,426 searched has an unlisted dip above the cutoff. Fake transits lasting
as long as Gaia's year-long orbits predict were found only 35% of the time, so this search is weak for the longest orbits.
"On no list we read" never means new.

## The idea in plain words
Gaia DR4 lists stars that wobble on the sky because an unseen companion pulls on them, and it gives each orbit's period
and tilt. If the orbit is seen edge-on, the companion crosses the star once per orbit and the star dims for a few
hours. For orbits of months to years TESS usually catches one crossing at most: a lonely dip, which on its own says
little. Here the two data sets are put together: Gaia says which stars could line up and how long an orbit lasts, TESS
shows whether a dip is there, and for a dip that passes the vetting tests we ask three questions. Does the dip come
when Gaia's orbit allows a crossing? Does its length fit that orbit? And when should it come back?

## What was done (scripts/, in order)
1. **Stars.** The 10,178 low-mass companions (under 80 Jupiter masses) from the Gaia DR4 wobble searches of 3 Dec 2026
   (the labelled list in the project folder, gates W0 to W5), joined to Gaia's full orbit table, which was read again
   from **ESA's bulk files** (cdn.gea.esac.esa.int, 1,788 files, 7 Dec 2026 about 07:50 UTC; no query service was needed).
   For each orbit, 4,000 draws within Gaia's errors give the chance that a Jupiter-size companion crosses the star
   (`s01b`). **2,007 stars have a chance of 1% or more** (1,734 in the brown-dwarf range, 273 in the planet range; median
   period 1,480 days, median chance 2.4%). Gaia marks values it held fixed with an error of 1e10: those are treated
   as exact (a first pass got this wrong for 23 stars; fixed before the numbers below).
2. **TESS match** by position at MAST (`s02`): all 2,007 matched (median 0.004").
3. **Search** (`s03`, DIPLO 0.11.2 `transit.single`, unchanged): TESS-SPOC full-frame light curves, QLP where there is
   none; right way up and upside down with identical steps. **1,426 searched** (971 TESS-SPOC, 455 QLP); **581 have no
   light curve in either archive: unmeasured** (`data/not_searched_no_light_curve.csv`; most are fainter than T = 13.5).
4. **Vetting tests** (`s04`, frozen `single_transit_gates_v5`, unchanged) on all 4,455 events above SES 7 (2,252 dips,
   2,203 upside-down bumps), including the known-object, asteroid and empty-sky checks.
5. **Cutoff** (`s07`, `sgates.ses_cutoffs` for 1,426 stars): short dips 30.93, long dips (6 h or more) 16.08. The
   upside-down run's own best survivors were 16.87 and 13.88, below both.
6. **Fakes** (`s06`): on every searched star one fake dip of a Jupiter-size object lasting as long as Gaia's orbit says
   (median 1.3% deep, 23 hours).
7. **The surviving dip**: pixel test (`s08`), dip shape (`s14`), Gaia's per-pass positions and our own orbit fit
   (`s09`, `s10`, `s13`), Gaia's brightness readings (`s12`), sectors without a light curve (`s11`), period and next
   dates (`s15`), published lists (`tools/prefilter.py --wide`) and the literature look-up (`tools/literature.py`).

## What we found (`numbers.json`, `data/events.csv`)
| Step | Dips (real) | Bumps (upside-down) |
| --- | --- | --- |
| Events above SES 7 | 2,252 | 2,203 |
| Pass every vetting test except the cutoff | 21 | 12 |
| Above the cutoff | **1** (TIC 144818726, SES 63.2) | 0 |

The next best real dips that pass the other tests score 13.4 (TIC 220404359) and 13.1 (TIC 382517786), below the long-dip
cutoff of 16.08 and no better than the best upside-down bump (13.9): not signals.

**Already on a list, so set aside** (hunts skip listed stars; they are useful as a check that the search works): three
stars with a clean lonely dip are known hosts, CTOI 13344668.01 (1.9% dip, SES 30; Gaia orbit 141.7 d, 76 Jupiter masses),
CTOI 155947147.01 (0.78% dip, SES 17; Gaia orbit 85.6 d, 63 Jupiter masses) and HD 178911 B (TIC 42812945, a 1.0% dip
at SES 10.3, below the cutoff; Gaia's 71.5-day orbit is the published planet's 71.48 days). Nobody here has checked
whether those dips fit Gaia's orbits: queued as a labelled check of known objects (Q-0113).

**How many should there have been?** If every one of these Gaia orbits were a real Jupiter-size companion, about 24
crossings would have fallen on a half-day with TESS data, and about 13 of those on stars where the planted fake was
found (`numbers.json` `expected`; crude: it trusts Gaia's tilt errors and uses one fake per star). We see 1 unlisted and
2 listed above the cutoff. So, as in [TTS-0166](../TTS-0166/README.md), fewer than Gaia's orbits predict (likely, not
measured well: 3 seen has a 95% range of about 1 to 9).

**Fakes:** 501 of 1,426 recovered (35%, 95% range 33-38%). By length: under 10 h 60% (139 of 232), 10-15 h 51% (90 of
178), 15-24 h 47% (161 of 344), over 24 h 17% (111 of 672). By brightness the share stays between 29% and 45%. Most
losses: not found at all (239), data-coverage test C2 (172), below the cutoff (160), quality flags C4 (124), background
C5 (120).

## The lead: TIC 144818726 (Gaia DR4 5329080079547582336)
A Sun-like star (TIC: 6,133 K, 1.07 solar radii; Gaia G 10.6) 167 parsecs (about 545 light-years) away in Vela (RA 131.268, Dec -48.201).
Gaia DR4 lists a 75.68 +- 0.16 day wobble for it (type OrbitalAlternative, held circular, significance 11.9; companion
about 63 Jupiter masses if dark). Files: `data/lead_144818726/`.

| Check | Result |
| --- | --- |
| The TESS dip (sector 36, 10-minute data) | mid-time BTJD 2287.8551 +- 0.0005, depth 0.946 +- 0.014%, 4.20 +- 0.06 h from first to last contact, sides 0.40 h, flat bottom 3.4 h: a clean, central crossing by an object 0.097 of the star's width, about **1.0 Jupiter radius** (`shape_144818726.json`) |
| Frozen single-dip vetting tests | pass, all 17 (camera common mode, coverage, flags, background, centroid, symmetry, quiet star, size, asteroid, empty sky) |
| Which star dims (DIPLO pixel test, `deep_tests_v14`) | **not measured** by the test's own rule: it cannot separate the target from a G = 16.85 star 1.35" away. That neighbour holds about 0.3% of the light in Gaia's G band, so even if it vanished it could not make a 0.95% dip, and Gaia, which resolves the two, saw the same 1% dip on the target. Every star farther than 4" is ruled out (dchi2 29 or more). Centroid shift 1.9" +- 1.1" |
| A second dip in **Gaia's own brightness readings** (DR4 epoch photometry, ESA bulk files) | of 88 readings (scatter 0.10%), exactly two are low: BTJD 999.021 and 999.095 (5 Sept 2017, two looks 1.8 h apart), by 1.02% and 0.81% in G, with the blue and red channels low too. Every other reading is within 0.22% of normal |
| Spacing of the two dips | 1,288.8 days = 17 x **75.8116 +- 0.0030 days**. Gaia's wobble period: 75.68 +- 0.16 (catalogue), 75.80 +- 0.09 (our fit). 16 or 18 turns would need 80.5 or 71.6 days, far outside Gaia's range |
| Shorter periods (a half, a third ... a sixth) | ruled out: TESS has good data at times those would predict and shows no dip (`submultiples_144818726.json`) |
| Other TESS sectors at the 75.81-day rhythm | **no data at any other predicted time** (one falls in the sector 8 data gap). Sectors 61 and 89 would have covered two crossings, but the star sat just off the imaging area of the chip (prediction written before looking: `data/prediction_before_look.md`, commit a2d65b7): not measured |
| Does Gaia's orbit put a crossing at the dip? Circular orbit (Gaia's catalogue shape) | **no**: crossings 13.6 days before and 24.3 days after the dip, and the tilt is 100 degrees |
| Same, orbit shape left free (our fit to Gaia's 83 usable passes, period fixed at 75.8118 d) | the stretched orbit fits better (chi2 86.6 against 117.2 for circular) with eccentricity 0.59-0.97 and **tilt 85-96 degrees, edge-on**. An orbit with a crossing at the dip, a tilt of 89.65 degrees, eccentricity 0.75 and a crossing as fast as the 4.2-hour dip needs fits within 1.1 of the best chi2. Companion mass in that fit: about 84 Jupiter masses |
| How special is the dip's timing? | modest: of 150 made-up dip times spread over the orbit, 10% fit Gaia's positions as well as the real one (**p = 0.10**) |
| Length of the dip | 4.2 h is half of what a circular 75.8-day orbit gives (8.7 h): it needs a stretched orbit (eccentricity above 0.62) with the crossing near closest approach, which is what the free fit prefers |
| Gaia's radial velocities | the star's speed along our line of sight varies (20 measurements, goodness of fit 12.3, p = 0): a heavy companion, as the wobble says |
| Published lists | no TOI, CTOI or SPOC TCE (lists fetched 6 Dec 2026), no TESS-SPOC full-frame detection report (MAST, 7 Dec 2026 08:20 UTC); not on Gaia DR4's transit, eclipsing-binary, compact-companion or wobble-candidate lists; not in VSX, the TESS eclipsing-binary catalogue or the vetted table of the TESS Ten Thousand (VizieR Harvard copy; SIMBAD Harvard copy). The wide pre-filter look-up marks it "listed" only because a PLATO target-sample table (Boettner+ 2024) names exoplanets in its title: a sample list, not a detection |
| Literature (`literature/144818726/`, 27 of 27 look-ups answered, 7 Dec 2026 08:12 UTC) | 5 papers hold the star in a table: red-clump calibration (2018), open clusters (2018), candidate visual binaries from Gaia + 2MASS colours (Medan+ 2023: a "red candidate binary", which the 1.35" neighbour would explain), PLATO yields (2024), TESS Ten Thousand target list (2025, the unvetted table). None reports dips or a companion orbit |

**Reading.** Two dips of the same depth, seen by two spacecraft three and a half years apart, spaced by a whole number of
the period at which Gaia independently sees the star wobble: the companion Gaia weighs is very likely what crosses the
star. Its size (1.0 Jupiter radius) and mass (65 to 100 Jupiter masses, depending on the orbit's shape) put it at the
border between brown dwarfs and the smallest stars. Not settled: the orbit's shape (Gaia's catalogue says circular, the
dip needs it stretched, and our fit of the stretch is loosely pinned, with resampled fits jumping between circular and
extreme); the timing test is only p = 0.10; TESS has no second dip. **Tier: Unconfirmed signal** (when in doubt,
downgrade). It is not a planet candidate and nothing here is confirmed.

**Next dips** (`predict_144818726.json`; the dip lasts 4.2 h; the star is at Dec -48, visible from the southern
hemisphere only):

| Turn | Mid-dip, UTC | Mid-dip, Pacific | Give or take |
| --- | --- | --- | --- |
| 28 | 5 Jan 2027 01:52 | 4 Jan 2027 5:52 PM | 2.0 h |
| 29 | 21 Mar 2027 21:19 | 21 Mar 2027 2:19 PM | 2.1 h |
| 30 | 5 Jun 2027 16:52 | 5 Jun 2027 9:52 AM | 2.1 h |
| 31 | 20 Aug 2027 12:24 | 20 Aug 2027 5:24 AM | 2.2 h |
| 32 | 4 Nov 2027 07:51 | 4 Nov 2027 12:51 AM | 2.3 h |
| 33 | 19 Jan 2028 03:15 | 18 Jan 2028 7:15 PM | 2.4 h |

A 1% dip on a magnitude 10.6 star is within reach of a small telescope. A dip at one of these times would confirm the
rhythm; clear data covering a whole window with no dip would rule this reading out. Watching for it is queue item Q-0112.

## Not measured
581 of 2,007 stars (no TESS-SPOC or QLP light curve; light curves from the images were not built). TRICERATOPS (built
for planets; the object here is too heavy for it to be the question). Odd/even depths (one TESS dip). The pixel test's
verdict (see above). Whether the 1.35" neighbour moves with the star (Gaia gives it no parallax). Ground-survey light
curves. The dips of the three listed stars against their Gaia orbits. Gaia's `t_periastron` zero point was not
needed: every timing statement comes from our own fit of Gaia's per-pass positions.

## Suggested test improvements
1. **DIPLO's single-dip search loses long dips** (measured here: 17% of fakes over 24 h recovered against 60% under
   10 h; boxes stop at 15 h and the 2-day running median flattens day-long dips). A year-long orbit gives a
   day-long crossing, so the longest-period companions are the ones this search sees worst. Filed as finding F-0020.
2. **Gaia's brightness readings as a second date for any lonely dip** (queue item Q-0055): it took one read of ESA's
   bulk files and turned a lonely dip into a rhythm. Worth running on every past single-dip lead.
3. **Pre-filter wide mode** counts a target-sample table as "listed" when its title names exoplanets (seen once).

## Files
`scripts/` (s00 to s15 in the order above; `rr.py` and `common.py` copied from TTS-0183), `data/sample.csv` (the 2,007
stars), `data/run/*.jsonl.gz` (every search result, gate result and fake), `data/events.csv`, `data/fakes.csv`,
`data/expected_per_star.csv`, `data/lead_144818726/` (dip light curve, shape, pixel test, Gaia positions and brightness
readings, orbit fits, prediction, pre-filter), `literature/144818726/`, `numbers.json`, `provenance.json`. The Gaia
orbit table (2.5 GB) and the light curves stay on local disk: `s00` and `s03` fetch them again. Verdict rows: sample
`gaia-dr4-wobble-single-dips`.
