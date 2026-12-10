# TTS-0298: How many separate dips does Gaia's list of possible transits rest on? All 1,007 stars (queue Q-0111)

**Result: 478 of the 1,007 stars (47.5%, 95% range 44.4-50.6%) rest on 3 or fewer separate Gaia dips, and 369 (36.6%, 33.7-39.7%)
rest on exactly 3.** The median star rests on 4 dips. Every star's Gaia snapshots could be read (0 unmeasured). This is
information for the TESS vs Gaia page: no TESS search was done in this step. Source: `data/result.json`, `data/dip_counts.csv`.

## Idea and prediction (written before the count)
Gaia takes about 100 short snapshots of each star. A star is listed as a possible transit when a few of them catch it dimmed
on one rhythm. Earlier run TTS-0225 found that stars resting on only 3 dips more often fail a TESS check. Prediction: a sizable
share of the full list (all rows of `gaiadr4.vari_planetary_transit`) rests on exactly 3 dips, and any star whose snapshots
could not be read would be recorded as unmeasured. **Met**: 36.6% rest on exactly 3; none were unmeasured.

## What was done (`scripts/`, `data/`)
1. `s00_vpt.py`: all 1,007 rows of `gaiadr4.vari_planetary_transit`, from the Heidelberg (ARI) copy of the Gaia archive
   (it answered; ESA's copy was the fallback and was not needed).
2. `s01_fetch_all.py` (copied from TTS-0225, now for all rows): Gaia G snapshots from ESA's bulk `Photometry/EpochPhotometry`
   files, range reads, 585 sky regions, 12,835 files, 338 seconds. All 1,007 stars found (101,566 snapshots; median 94 per star).
3. `s02_count.py`: the TTS-0225 counting rule, unchanged: snapshots within half of Gaia's dip length of Gaia's own dip times;
   dips more than 1 day apart are separate.
4. **Known answer first:** the same code reproduces the TTS-0225 count for all 153 of its stars (153 of 153 identical).

## Numbers (`data/result.json`)
| Separate dips | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8+ |
|---|---|---|---|---|---|---|---|---|---|
| Stars | 1 | 31 | 77 | 369 | 243 | 128 | 71 | 34 | 53 |

Caveats: a count of 3 does not make the signal false; 3 low snapshots can also be noise or real. One star has no snapshot
inside a dip on Gaia's own ephemeris. This is a count of Gaia's data, so there is no upside-down copy or planted fake test.

## Hunch
Hunch: none this run.

## Suggested test improvements
none
