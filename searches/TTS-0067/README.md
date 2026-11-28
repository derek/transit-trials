# TTS-0067: Self-lensing flashes from dark companions in Gaia binaries (slice 1)

**Result: no self-lensing flash found in 205 stars; none was really expected.** The search would have caught
roughly one in five of the flashes these stars should make, and only about one of the 205 is likely to be
lined up well enough to make one at all, so this is a clean negative, not a strong limit.

## The idea in plain words
When a white dwarf (a dead star about the size of Earth but with most of the Sun's mass) passes in front of its
partner star, its gravity bends the partner's light like a lens. Instead of a dip, the star gets slightly
*brighter* for a few hours, once every orbit. NASA's Kepler found a few systems like this (KOI-3278,
Kawahara et al. 2018). This search turns our dip finder upside down to look for such brightenings.

## Sample (scripts/s01_select.py)
- Gaia DR3 orbits of wobbling stars (100,000 in the project copy), periods 10-1000 days, distance known to 5 sigma,
  orbit tilted 80-100 degrees (close to edge-on, from Gaia's orbit shape): 13,545.
- Main-sequence stars whose wobble is too big for any partner that shines: we compare the wobble size with the
  largest one an ordinary partner star, or a close pair of stars, could give (the "AMRF" test of Shahaf et al.
  2019, here with the simple rule light ~ mass^3.5, so approximate). Orbit significance > 10: 1,128 stars.
  Their implied dark partners weigh 0.4-1.9 Suns (median 0.68): white-dwarf-like.
- Of those, 205 have TESS-SPOC full-frame light curves (nearest target within 4", median 0.4"): `data/sample.csv`.

## Search (scripts/s02_search.py, s04_analyse.py)
- Real run: the light curve is flipped (2 - flux) so a brightening becomes a dip, then the toolkit's single-dip
  search (`tools/transit/single.py`, 2-15 h boxes, SES score). Upside-down (null) run: the same search on the
  unflipped light curve (it finds dips). Identical binning, detrending and clipping.
- Each star's 5 strongest events in each run go through the same frozen quality gates of
  `calibration/single_transit_gates_v2.yaml` (C0, C2-C10: coverage, sector edges, quality flags, background,
  centroid, symmetry, nearby bump, quiet star, local depth). Not applied: the planet-only gates (size, duration),
  the catalogue gates and the camera-wide test C1. Asteroids were to be checked only for survivors (there were none).
- Cutoff = highest null event that passes the gates, never below the frozen v2 values: under 6 h **181.3**
  (set by a real 9%-deep eclipse on TIC 79317673, see below), 6 h and longer **11.03** (the frozen floor; every
  long null event passing the gates was weaker).
- Result: 309 real events, 10 pass the quality gates (best SES 13.3, 2 h, TIC 65264175, below 181.3); **0 above the
  cutoff**. Most real events fail the coverage gate C2 (214), i.e. they sit at gaps and sector edges.

## What the search can find (scripts/s03_inject.py, 820 fake flashes)
One fake brightening per star and size, at a random time, lasting the star's predicted flash length (2-15 h),
found only if it passes the same gates and cutoff:

| Flash size | Found | 95% range |
| --- | --- | --- |
| 0.05% | 0/205 | under 1.8% |
| 0.1% | 2/205 | 0.3-3.5% |
| 0.3% | 43/205 | 16-27% |
| 1% | 88/205 | 36-50% |

The flashes we predict for these stars are 0.11-0.69% (10-90%, median 0.31%) and 8-25 h long (median 13.6 h;
the search's longest box is 15 h). Many large fakes are lost to the quality gates (1%: 162 pass the score, 88
also pass the gates; C4 quality flags and C2 coverage first), because most stars have only 1-4 sectors.

## How many flashes should we have seen?
Each star's flash recurs once per orbit (median ~300 days here) and TESS saw most stars for only 2-4 sectors,
so if every star were perfectly edge-on about 44 flashes would fall in the data. A flash also needs the orbit
lined up to within the star's size, which, given the 80-100 degree cut, happens for about 1.3 of the 205 stars
(`numbers.json`, `expected_lensing_stars_seen`). With ~20% found, about 0.3 detections were expected. Gaia's
tilt values have errors of several degrees, so this is a rough figure.

## By-product: deep dips on "dark partner" stars
The upside-down run found real eclipses (up to 27% deep) on 38 sample stars (`data/deep_dips.csv`, dips deeper
than 0.5%; many are sector-edge ramps). A white dwarf cannot cause a dip of several percent, so real eclipses on
these stars most likely mean the "dark" partner is really a close pair of stars (a triple system) or the star's
own light is blended. Strongest: TIC 406343246 (13% dips, Gaia period 506 d), TIC 79317673 (9.5%, 294 d),
TIC 212773679 (4% dips repeating, 460 d), TIC 307438724 (6.5%, 198 d), TIC 158273850 (2.6%, 214 d). Not
vetted here (catalogue look-ups timed out); queued in the hourly ledger as a follow-up.

## Records
- Verdicts: runs `2026-11-28_self-lensing-gaia-dark-companions-s1_5771d4` (real) and `_aaf3c2` (upside-down),
  `search.screened` + `search.ses` per star.
- Numbers: `numbers.json` (recompute with `python3 scripts/s04_analyse.py`). Events: `data/events.csv`.
- No known self-lensing system was in the sample, so no blind recovery test; KOI-3278 is a Kepler star (too faint
  for TESS at 0.1%) and waits for the Kepler integration.

## Rerun
Scratch folder: `python3 s01a_target_lists.py` (TESS-SPOC target lists into `tl/`), `python3 s01_select.py step1`,
`python3 s01b_gaia_source.py`, `python3 s01_select.py`, then copy `sample_all.csv` to `data/sample.csv`. In the repo:
`NUMBA_NUM_THREADS=1 python3 searches/TTS-0067/scripts/s02_search.py`, `s03_inject.py`, `s04_analyse.py`,
`TT_MODEL=<model> s05_verdicts.py`. Light curves come through `lccache`.
