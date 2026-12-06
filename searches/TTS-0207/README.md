# TTS-0207: TESS check of sixteen more Gaia transit candidates that are on no NASA list (ledger line B28o)

**Result: no planet candidate, one unconfirmed signal that passes every cheap test and the expensive tests run so far.**
All 16 stars were measured, and 6 dip at Gaia's period (6 of 16, 95% range 18-61%). One of the six, **TIC 331695337**
(Gaia-TROI-00902, a dip of about 1,550 ppm every 1.7864 days on a star about 1.7 times the Sun's size), passes every one of
DIPLO's cheap vetting tests, shows no odd/even difference and no dip half a cycle later, and passes the star-density, LEO-Vetter
and hold-out tests. Which star in the TESS images dims (the pixel test), TRICERATOPS and SIMBAD are **not measured**, so it stays an
**unconfirmed signal**, not a candidate. Of the other five, two are giant-sized, one is too big for a planet, and two look like
star pairs or a restless star.

## The idea in plain words
Gaia's space telescope lists 1,007 stars it thinks dim like a planet crossing the star (`vari_planetary_transit`); 468 are on
no TOI, CTOI or NASA list. The scouting thread (`ops/astrobot/dr4_scout/`) screened them with a crude rule written once and
not tuned (the "clean" filter in its README), which leaves 160. This run takes rows 127-142 of that list sorted by brightness
(Gaia G 14.24 to 14.42, `data/rows127_142.csv`; `scripts/s00_rows.py` rebuilds the list and checks that rows 111-126 match
TTS-0205 exactly). None had been checked before (`data/shortlist.csv`).

## What was done (`scripts/`, `data/`)
Scripts are copies of TTS-0205's, DIPLO 0.8.0 (the pinned version) and its frozen tests, unchanged (`periodic_gates_v10`
cheap tests, `deep_tests_v9` expensive tests; `periodic_gates_v8` mask for the search, as in TTS-0200 to 0205).
1. TIC match by position (15 arcsec, Gaia G within 0.5 mag): 16 of 16 matched (`data/sample.csv`), TIC 8.2 from VizieR's
   Harvard copy (`IV/39/tic82`), the same release MAST serves. All 16 were observed by TESS (2 to 42 sectors).
2. **Light curves.** Only TIC 451078748 has an MIT QLP light curve. For the other 15, no QLP or TESS-SPOC file exists at MAST
   (`scripts/s01a_qlp_check.py`; these stars are fainter than those pipelines' usual limit). As the project's rule asks, another
   source of the same TESS data was used: **full-frame image cutouts from MAST TESScut** (15x15 pixels, the last 4 sectors
   each, 57 sectors), made into light curves with a simple 3x3-pixel aperture (`scripts/s01b_tesscut.py`, the recipe of
   TTS-0205, not corrected for crowding). The light curves (14 MB) are kept outside the repository in the project folder
   (`hourly-searches/outputs/TTS-0207/tesscut_lc/`); `scripts/s01b_tesscut.py` with `data/tesscut_sectors.json` remakes them.
3. DIPLO periodic search, 0.4-15 d, **real and upside down**, plus **one planted fake** per star (2,000 ppm, 2.5 h, 3.3 d)
   (`data/search.jsonl`).
4. A direct fold at Gaia's period and at 1/3, 1/2, 2/3, 3/2, 2 and 3 times it, with Gaia's duration, real and upside down
   (`data/fold.csv`, summary `data/numbers.json`). The rule for "dips at Gaia's period", unchanged since TTS-0198: fold
   signal-to-noise at least 7 and more than twice the upside-down fold.
5. For the 6 stars that dip: DIPLO's cheap tests (`data/gates_v10.json`, `logs/s05.log`), a hand odd/even and half-cycle check
   (`logs/s07.log`), NASA's and other published lists (`transit.known`, and **NASA's TESS-SPOC full-frame detection reports,
   read at MAST** 11:45 UTC: none exists for any of the 6), and the TESS Ten Thousand and SuperWASP eclipsing-pair lists and
   VSX (`data/lists.json`, VizieR Harvard copy); literature look-up (`tools/literature.py`) for four of them (`literature/`).
6. For the one star that passed every cheap test, DIPLO's expensive tests (`deep_periodic`, `scripts/s11_deep.py`,
   `data/deep_331695337.jsonl.first`, `logs/s11_331695337_first.log`) and the pixel test (`scripts/s10_pixel.py`, `logs/s10_331695337.log`).

## What we found (`data/numbers.json`, `data/fold.csv`, `logs/s05.log`, `logs/s07.log`)
| Gaia candidate (TIC) | Gaia period | Light curve | Fold at Gaia period, real / upside down (S/N) | Planted fake found | Outcome |
| --- | --- | --- | --- | --- | --- |
| 01136 (451078748) | 2.116 d | QLP | 3.4 / 2.6 | no | no dip |
| 01150 (358681723) | 3.194 d | TESScut | **11.7 / 3.1** | no | fails out-of-dip flatness (3.6 vs 3) and size (12.3 Earth radii) |
| 01058 (249236416) | 0.859 d | TESScut | 3.0 / 2.3 | yes | no dip |
| 01209 (431909928) | 3.958 d | TESScut | **29.4 / 3.3** | no | ~1.07%, fails only size (12.2 Earth radii): giant-sized lead |
| 00848 (238821502) | 5.120 d | TESScut | 3.5 / 2.6 | no | no dip |
| 00941 (343439709) | 6.066 d | TESScut | 3.1 / 2.5 | yes | no dip |
| 00909 (125604205) | 2.416 d | TESScut | **21.8 / 2.4** | no | ~1.0%, fails only size (17.7 Earth radii): too big for a planet, likely a star pair |
| 00853 (470889000) | 2.235 d | TESScut | **19.7 / 2.1** | no | ~5,200 ppm; search prefers half the period, which fails the second-dip, flatness and size tests: pair-like |
| 00957 (310833404) | 2.450 d | TESScut | 3.8 / 4.0 | no | no dip |
| **00902 (331695337)** | 1.786 d | TESScut | **16.9 / 3.3** | yes | **passes every cheap test** |
| 00842 (203009377) | 2.895 d | TESScut | **8.8 / 1.7** | no | equal dips half a cycle later, so it dips every 1.447 d; fails flatness badly (50 vs 3): restless star or pair |
| 01185 (53688743) | 3.803 d | TESScut | 2.2 / 5.4 | no | no dip |
| 00896 (160551250) | 0.848 d | TESScut | 1.8 / 1.2 | no | no dip at Gaia's period (a strong, unrelated 2.639 d signal, SDE 140) |
| 01226 (363521978) | 9.041 d | TESScut | 4.3 / 0.1 | no | below the rule (search peak at half Gaia's period, 4.52 d, SDE 24.7) |
| 01192 (192311174) | 1.143 d | TESScut | 8.2 / 4.2 | yes | below the rule (not twice upside down; search peak 1.1433 d, SDE 20.9) |
| 01141 (147029222) | 1.855 d | TESScut | 0.0 / 0.0 | no | no dip |

- **TIC 331695337 (Gaia-TROI-00902), 1.7864 days: unconfirmed signal.** A dip of about 1,550 ppm (odd 1,540 +- 110, even
  1,560 +- 100 ppm, 0.1 sigma apart), 53 dips in the 4 sectors used, no dip half a cycle later (0 +- 75 ppm). DIPLO's search
  finds the same period on its own (1.7864 d, SDE 27; the upside-down copy's best is SDE 10.2) and all frozen v10 cheap tests
  pass. Star: TIC radius 1.66 solar, 6,280 K, no other TIC star within 15 arcsec. A planet-sized body would be roughly 7 Earth
  radii (size test value under 8), before any correction for neighbours' light.
  Expensive tests (`data/deep_331695337.jsonl.first`): star density **pass** (the dip's shape fits this star), LEO-Vetter **pass**,
  hold-out **pass** (seen again in both halves of the data, weaker half S/N 10.4 over 27 dips); radius-ratio shape test
  **not measured** (light curve too noisy to rule out a large body). **Pixel test not measured**: DIPLO's pixel step found
  no in-dip cutout data for this star (`logs/s10_331695337.log`), so a neighbouring star making the dip is not ruled out.
  **TRICERATOPS not measured**: a second run of the same tests reached TRICERATOPS at 12:13 UTC and was stopped unfinished
  at the hourly time box (12:28 UTC); an unfinished run is never a pass.
- **TIC 431909928 (Gaia-TROI-01209), 3.9576 days: giant-sized lead.** About 1.07% deep, odd/even 0.6 sigma, no half-cycle dip,
  fails only the size test (12.2 Earth radii on a Sun-sized star). By the project's rule a dip that fails only the size test is
  a lead, never a pass. The literature look-up's one catalogue row (J/ApJS/279/50 table2) is the TESS Ten Thousand target list,
  which lists every star searched and says nothing about eclipses; the vetted eclipsing-pair table (table3) does not have it.
- These six are on no TOI, CTOI, SPOC TCE, T16 or NASA archive list, have no NASA TESS-SPOC full-frame detection report, and
  are not in the TESS Ten Thousand or SuperWASP pair lists or VSX. That only says no list we checked has them. The literature
  look-up for TIC 331695337, 431909928, 203009377 and 470889000 found no ADS full-text paper naming them and no catalogue that
  says anything about a dip; **SIMBAD did not answer** at either copy (Harvard timed out, Strasbourg HTTP 404), so its names and
  references are not measured.
- The photometry is our own simple aperture on crowded 21-arcsecond TESS pixels, not corrected for neighbours' light.
- **Planted fakes:** found in 4 of 16 stars (25%, 95% range 10-49%), as low as in TTS-0203 to 0205. So "no dip" on the ten
  quiet stars is a weak negative.
- **Counts for lead H-0194.** 6 of 16 measured stars dip at Gaia's period (95% range 18-61%). With the running count (23 of 107
  after TTS-0205) that is 29 of 123 measured unlisted stars (24%, 95% range 17-32%).
- **Numbers for lead H-0205** (not a test of it): 6 of the 15 stars measured from our own cutouts dip (40%), 0 of 1 with a
  QLP light curve.

## Hunch
Hunch: none this run. (The cutout-versus-pipeline pattern is already lead H-0205; this run's numbers are listed above for it.)

## Suggested test improvements
none

## Follow-up queued (ledger)
TIC 331695337: the pixel test (DIPLO's pixel step found no usable in-dip cutout image for this star; the cause was not
found in this hour, and TTS-0205's three signals are also cutout-only stars, so the same may happen there), TRICERATOPS
(about 70 minutes, run alone), and SIMBAD when a copy answers. Flag the project lead only if it survives.

## Sources and files
Gaia lists from the scout thread (`ops/astrobot/dr4_scout/`, ESA TAP of 5 Dec 2026). TIC 8.2 from VizieR's Harvard copy
(`IV/39/tic82`); TESS sectors and full-frame cutouts from MAST TESScut through the shared cache; MIT QLP light curve via the
shared cache (MAST had no QLP or TESS-SPOC file for the other 15 stars, 6 Dec 11:40 UTC); TOI, CTOI, TCE, T16 and NASA archive
lists from DIPLO's saved copies; NASA's TESS-SPOC full-frame reports from MAST (6 Dec 11:45 UTC). Pair lists and VSX via
VizieR (Harvard copy); ADS and VizieR via `tools/literature.py`. DIPLO 0.8.0 in a fresh virtual environment. Topic intro and
this README written by hand.
