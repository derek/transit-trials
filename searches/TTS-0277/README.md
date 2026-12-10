# TTS-0277: Single transits around K dwarfs (slice 8, the next 400 brightest) — Q-0024

**Result: no single transit found on 400 more K dwarfs; a clean negative, as predicted.** No lone dip passed every
vetting test and stood above the cutoff. Three real dips passed every test and all three sit far below it (the
strongest scored 9.43 against a cutoff of 15.82). The search is weak for small planets: with this slice's cutoffs it
recovered 17 in 100 fake single transits of 6-Earth-radius planets and none of the 2-, 3- or 4-Earth-radius ones, so
this is not a strong limit.

## Idea and prediction
A planet on a long orbit crosses its star so rarely that TESS often sees it once. Repeating-dip searches miss it, so
we look for one lone dip, on K dwarfs (orange stars a bit smaller and cooler than the Sun), where the same planet makes
a deeper dip. **Prediction (written before the run):** probably nothing survives, as in slices 1-7 (the last five
were negative); stars where planted fake dips are not recovered count as unmeasured, not as clean. **Met:** nothing
survived; no star was unmeasured for lack of data (0 of 400), but small planets could not have been seen (below).

## Sample (scripts/s01_sample.py)
- The next 400 by brightness (TESS magnitude 11.457-11.643) of `../TTS-0095/data/not_yet_searched.csv`, planet run 3's
  K-dwarf list (Teff 3,900-5,200 K, within 150 pc, at least 10 TESS-SPOC sectors): `data/sample.csv`. The other 1,357
  stars are in `data/not_yet_searched.csv` for later slices.
- The published-list pre-filter (`tools/prefilter.py`) was not run: it works by star and period, and slices 1-7 of this
  search did not use it (it would take about 20 minutes for 400 stars). Known planet hosts and NASA detections at the
  dip's time are still removed by the single-dip gates K0 and K1.

## Search and vetting tests (scripts/s02_search.py, s03_gates.py, s05_analyse.py)
- Light curves: TESS-SPOC from the shared cache (`lccache`); toolkit single-dip search (2-15 h boxes, score = depth /
  measured scatter, "SES"), on the real curve (dips) and an upside-down copy (bumps), identical steps. 0 stars unmeasured.
- DIPLO 0.17.2, the newest official release (the same as the pin on 9 Dec 2026; `hunt_diplo.py show`, source `pypi-latest`).
- Gates: `calibration/single_transit_gates_v4.yaml`, as the queue file said (version 5 adds a sky-next-to-the-star check
  that needs extra downloads and was not used here). Events with SES > 7: 1,685 real, 1,551 upside-down.
- Cutoffs (`sgates.ses_cutoffs`, v4 floor for 400 stars or the upside-down maximum, whichever is higher): **24.50**
  under 6 h and **15.82** for 6 h and longer. The upside-down maxima were 15.86 (2 h, TIC 279511563) and 8.99 (15 h,
  TIC 21102991), so the floor set both. Upside-down bumps that passed every other gate: 7; real dips: 3.
- Most common first failures (real): poor coverage C2 627, busy camera time C1 492, NASA dip at that time K1 179,
  nearby bump C9 102, quality flags C4 88, edges C8 72 (`numbers.json`).

## The three real dips that passed the tests (all below the cutoff)
| Star | Score (SES) | Length | Depth | Size if real | Sector |
| --- | --- | --- | --- | --- | --- |
| TIC 237932905 | 9.43 | 15 h | 0.11% | ~3.2 Earth radii | 31 |
| TIC 229588573 | 7.73 | 15 h | 0.25% | ~4.3 | 75 |
| TIC 41590169 | 7.48 | 15 h | 0.11% | ~4.1 | 33 |

All three use the longest box the search tries (15 h), where slow brightness changes in the star most easily look like
a dip, and all score below the 15.82 cutoff. None is followed up. Every gate result is in `data/events.csv`.

## What the search can find (scripts/s04_inject.py, 400 fake single transits)
One fake dip per star and size on 100 random sample stars (seed 277), a random time with good data, depth for the
star's TIC radius, duration of a planet with period 30-400 d and impact parameter 0-0.9; same search, gates (asteroid
counted as clear) and cutoffs.

| Planet size | Median depth | Found by search | Passed gates | Above cutoff | 95% range |
| --- | --- | --- | --- | --- | --- |
| 2 Earth radii | 0.07% | 5/100 | 1 | 0/100 | under 3.7% |
| 3 Earth radii | 0.15% | 49/100 | 30 | 0/100 | under 3.7% |
| 4 Earth radii | 0.26% | 85/100 | 61 | 0/100 | under 3.7% |
| 6 Earth radii | 0.59% | 94/100 | 68 | 17/100 | 10.9-25.5% |

Slice 7 (TTS-0095, older v2 cutoffs) recovered 7/100 at 4 Earth radii and 24/100 at 6. Most of the loss here is the
cutoff: of the 43 four-Earth-radius fakes that passed every gate with a dip under 6 h, none scored above 24.50, and of
the 18 with a dip of 6 h or more, none above 15.82. This is the v4 design (a larger cutoff for a larger search); no gate
was changed.

## Hunch
Hunch: none this run.

## Suggested test improvements
None.

Files: the scripts write to `data/run/`; after the run the files were moved up to `data/` and `gated.jsonl` was gzipped
(over the 5 MB limit), so re-running needs `data/run/` recreated.
