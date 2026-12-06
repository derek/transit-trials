# TTS-0205: TESS check of sixteen more Gaia transit candidates that are on no NASA list (ledger line B28n)

**Result: no planet candidate yet, but three unconfirmed signals that pass every cheap test.** All 16 stars were measured,
and 9 dip at Gaia's period (9 of 16, 95% range 33-77%), far more than in earlier slices. Three of the nine,
**TIC 373806689** (2.554 days, about 2,400 ppm), **TIC 120592592** (3.420 days, about 1,900 ppm) and **TIC 121931822**
(3.938 days, about 2,400 ppm, borderline on size), pass every one of DIPLO's cheap vetting tests, show no odd/even
difference and no dip half a cycle later, and are on no NASA or other list we checked. The pixel test, DIPLO's expensive
tests, TRICERATOPS and the literature look-up did not fit in this hour and are **not measured**; a follow-up is queued. Until
then the three are **unconfirmed signals**, not candidates. Of the other six, three are already on a published list, and three
are giant-sized or look like star pairs.

## The idea in plain words
Gaia's space telescope lists 1,007 stars it thinks dim like a planet crossing the star (`vari_planetary_transit`); 468 are on
no TOI, CTOI or NASA list. The scouting thread (`ops/astrobot/dr4_scout/`) screened them with a crude rule written once and
not tuned (the "clean" filter in its README), which leaves 160. This run takes rows 111-126 of that list sorted by brightness
(Gaia G 14.00 to 14.24, `data/rows111_126.csv`; `scripts/s00_rows.py` rebuilds the list and checks that rows 95-110 match
TTS-0204 exactly). None had been checked before (`data/shortlist.csv`).

## What was done (`scripts/`, `data/`)
Scripts are copies of TTS-0204's, DIPLO 0.8.0 (the pinned version) and its frozen tests, unchanged (`periodic_gates_v10`
cheap tests; `periodic_gates_v8` mask for the search, as in TTS-0200 to 0204).
1. TIC match by position (15 arcsec, Gaia G within 0.5 mag): 16 of 16 matched (`data/sample.csv`), TIC 8.2 from VizieR's
   Harvard copy (`IV/39/tic82`), the same release MAST serves. All 16 were observed by TESS (4 to 26 sectors).
2. **Light curves.** Only 2 stars (TIC 388560514, 24782332) have an MIT QLP light curve. For the other 14, every QLP and
   TESS-SPOC file is missing at MAST (HTTP 404, not an outage: these stars, TESS magnitude 13.6-13.8, are fainter than those
   pipelines' usual limit). As the project's rule asks, another source of the same TESS data was used: **full-frame image
   cutouts from MAST TESScut** (15x15 pixels, the last 4 sectors each, 56 sectors), turned into light curves with a simple
   3x3-pixel aperture and background from the faintest far pixels (`scripts/s01b_tesscut.py`, the recipe of TTS-0179 and
   TTS-0052, not corrected for crowding). The light curves (15 MB) are kept outside the repository in the project folder
   (`hourly-searches/outputs/TTS-0205/tesscut_lc/`); `scripts/s01b_tesscut.py` with `data/tesscut_sectors.json` remakes them.
3. DIPLO periodic search, 0.4-15 d, **real and upside down**, plus **one planted fake** per star (2,000 ppm, 2.5 h, 3.3 d)
   (`data/search.jsonl`). The search script falls back to the TESScut curve when no QLP file exists.
4. A direct fold at Gaia's period and at 1/3, 1/2, 2/3, 3/2, 2 and 3 times it, with Gaia's duration, real and upside down
   (`data/fold.csv`, summary `data/numbers.json`). The rule for "dips at Gaia's period", unchanged since TTS-0198: fold
   signal-to-noise at least 7 and more than twice the upside-down fold.
5. For the 9 stars that dip: DIPLO's cheap tests (`data/gates_v10.json`, `logs/s05.log`), a hand odd/even and half-cycle check
   (`logs/s07.log`), NASA's and other published lists (`transit.known`, and **NASA's TESS-SPOC full-frame detection reports,
   read at MAST** 09:55 UTC: none exists for any of the 9), and the TESS Ten Thousand and SuperWASP eclipsing-pair lists and
   VSX (`data/lists.json`, VizieR Harvard copy). Verdicts run `2026-12-06_gaia-dr4-troi-unlisted-rows111-126_a7fd98`.

## What we found (`data/numbers.json`, `data/fold.csv`, `logs/s05.log`, `logs/s07.log`)
| Gaia candidate (TIC) | Gaia period | Light curve | Fold at Gaia period, real / upside down (S/N) | Planted fake found | Outcome |
| --- | --- | --- | --- | --- | --- |
| 00943 (388560514) | 2.756 d | QLP | **16.3 / 4.9** | no | giant-sized (11.5 Earth radii), odd/even 2.4 sigma |
| 01123 (390108346) | 7.202 d | TESScut | 5.3 / 6.3 | no | no dip |
| **00933 (373806689)** | 2.553 d | TESScut | **12.9 / 3.1** | yes | **passes every cheap test** |
| 01126 (264931309) | 5.640 d | TESScut | 0.1 / 0.1 | no | no dip |
| 01170 (147106037) | 3.604 d | TESScut | 7.8 / 4.5 | no | below the rule (not twice upside down) |
| 01196 (24782332) | 3.905 d | QLP | 3.0 / 3.0 | yes | no dip |
| 01267 (131498839) | 3.869 d | TESScut | **26.9 / 3.8** | no | dips every 1.93 d (half Gaia's period), ~1.3%: pair-like |
| 01157 (106059458) | 3.046 d | TESScut | 1.4 / 0.8 | no | no dip |
| 01023 (452932652) | 1.370 d | TESScut | **63.4 / 2.6** | no | already on a published list (1.37041 d) |
| 01125 (358463507) | 2.713 d | TESScut | **16.0 / 0.4** | no | already on a published list (2.7143 d) |
| 01119 (400123783) | 2.455 d | TESScut | **7.9 / 2.2** | no | already on a published list (2.45601 d) |
| 01121 (297054178) | 1.004 d | TESScut | 4.0 / 1.8 | no | no dip |
| 00956 (185337274) | 2.530 d | TESScut | 1.0 / 0.3 | no | no dip |
| **01248 (121931822)** | 3.939 d | TESScut | **17.9 / 5.2** | yes | **passes every cheap test (one peak; the top peak fails size at 8.1 vs 8)** |
| **01139 (120592592)** | 3.420 d | TESScut | **16.9 / 4.6** | yes | **passes every cheap test** |
| 01264 (72182758) | 3.499 d | TESScut | **22.8 / 2.8** | yes | fails the out-of-dip flatness test (5.0 vs 3), odd/even 2.6 sigma |

- **TIC 373806689 (Gaia-TROI-00933), 2.5537 days: unconfirmed signal.** A dip of about 2,400 ppm (odd 2,350 +- 240, even
  2,600 +- 230 ppm, 0.7 sigma apart), 41 dips in the 4 sectors used, no dip half a cycle later (280 +- 170 ppm); DIPLO's search
  finds the same period on its own (2.5537 d, SDE 38) and all frozen v10 cheap tests pass. Star: TIC radius 1.39 solar, 6,500 K.
- **TIC 120592592 (Gaia-TROI-01139), 3.4196 days: unconfirmed signal.** About 1,900 ppm (odd 1,940 +- 150, even 1,830 +- 150),
  30 dips, no half-cycle dip (0 +- 110 ppm); search peak 3.4196 d (SDE 21), all cheap tests pass. Star: TIC radius 0.94 solar,
  6,100 K. A second TIC star lies within 15 arcsec (`data/sample.csv`, `n_nearby` 2), so the pixel test matters here.
- **TIC 121931822 (Gaia-TROI-01248), 3.939 days: unconfirmed signal, borderline size.** About 2,400 ppm (odd 2,570 +- 200,
  even 2,320 +- 200), 25 dips, no half-cycle dip. The strongest search peak fails only the size test, by a hair (8.1 Earth
  radii against a limit of 8, on a 1.23 solar-radius star); the next peak at 3.947 d passes every test. When in doubt,
  downgrade: it is treated as giant-sized until a proper fit.
- These three are on no TOI, CTOI, SPOC TCE, T16 or NASA archive list, have no NASA TESS-SPOC full-frame detection report, and
  are not in the TESS Ten Thousand or SuperWASP pair lists or VSX. That only says no list we checked has them; the literature
  look-up (`tools/literature.py`) was **not run** in this hour and is required before any of them becomes a case.
- The photometry is our own simple aperture on crowded 21-arcsecond TESS pixels. A neighbouring star could make the dip (the
  pixel test is what checks that), and the depths are not corrected for neighbours' light, so sizes are uncertain both ways.
- **Planted fakes:** found in 5 of 16 stars (31%, 95% range 14-56%), about as low as in TTS-0203 and 0204. So "no dip" on the
  seven quiet stars is a weak negative.
- **Counts for lead H-0194.** 9 of 16 measured stars dip at Gaia's period (95% range 33-77%). With the running count (14 of 91
  after TTS-0204) that is 23 of 107 measured unlisted stars (21%, 95% range 15-30%).

## Hunch
Hunch, not a finding: the stars with no NASA or MIT pipeline light curve may be *why* some Gaia transit candidates are on no
NASA list. In this slice 8 of the 14 stars measured only from our own full-frame cutouts dip at Gaia's period (57%, 95% range
33-79%), against 14 of 91 (15%, 9-24%) in the earlier slices that used pipeline light curves (TTS-0198 to 0204). If NASA's
and MIT's searches never made a light curve for a star, no TOI could come from it. The test: count, over all 160 clean unlisted
stars, how often a dip at Gaia's period appears for stars with and without a pipeline light curve, using the same cutout
photometry for both (ledger lead H-0205). It could also be a side effect of our cruder photometry, which is what the same-
photometry comparison checks.

## Suggested test improvements
none

## Follow-up queued (ledger)
Pixel host test, DIPLO's expensive tests (`deep_periodic`, which runs TRICERATOPS on survivors) and the literature look-up for
TIC 373806689, 120592592 and 121931822, using the saved TESScut light curves. Flag the project lead only if one survives.

## Sources and files
Gaia lists from the scout thread (`ops/astrobot/dr4_scout/`, ESA TAP of 5 Dec 2026). TIC 8.2 from VizieR's Harvard copy
(`IV/39/tic82`); TESS sectors and full-frame cutouts from MAST TESScut through the shared cache; MIT QLP light curves via the
shared cache (MAST answered with HTTP 404 for the other 14 stars' QLP and TESS-SPOC files, 6 Dec 09:43 UTC); TOI, CTOI, TCE,
T16 and NASA archive lists from DIPLO's saved copies; NASA's TESS-SPOC full-frame reports from MAST (6 Dec 09:55 UTC). Pair
lists and VSX via VizieR (Harvard copy). DIPLO 0.8.0 in a fresh virtual environment. Topic intro drafted with the Platform
credit; this README written by hand to stay in the time box.
