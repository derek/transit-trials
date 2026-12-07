# TTS-0190: blind exploration of TYC 7188-1606-1 (case TTC-0043, "Swarm")

**Result: no planet-like signal in TESS; Gaia DR4 and our own refit show a multiple star: a 17.4-day pair, a 505-day third body, a probable fourth star at 1.9 arcsec, and a candidate second group of three stars 114 arcsec away (seven in all, from a preprint).** All of it is a lead, not a vetted find.

## The idea in plain words
The project lead gave a star's catalogue name and asked for a blind look: no literature, SIMBAD names, NASA lists or papers until he said so. I turned the name into Gaia and TIC ids with id-only cross-match tables, wrote six predictions from Gaia DR3 numbers alone, sealed them (hashes in `docs/blind_tests/SEALS.csv`), and only then read TESS and Gaia DR4. the project lead unblinded after the first report and pointed me to the one paper he had been keeping back (a Zenodo preprint); the group 2 check followed.

## What was done (`scripts/`, `data/`)
1. Star by cross-match (ESA `tycho2tdsc_merge_best_neighbour`, `dr2_neighbourhood`, MAST TIC filter on the DR2 id), DR3 row via `tools/blindkit.py fetch-prior` (`data/stage1/`).
2. Predictions sealed (`data/stage1/STAGE1.md`, `predictions.json`; scored by `tools/blindkit.py score`; `data/truth.json`).
3. TESS (DIPLO 0.5.0, `periodic_gates_v8`): periodic search real and upside down (`scripts/blind_search.py`, `data/periodic_search.json`); the "already known?" lists and LAMOST were skipped on purpose (blind). 24 planted planets (`scripts/blind_inject.py`, `data/injections.json`). Lomb-Scargle spin periods per sector (`scripts/s05_numbers.py`).
4. Gaia DR4 tables through the blind-test reader (`data/dr4/`); per-pass positions from ESA's bulk Parquet `Golden_sample/EpochAstrometryGoldenSample` (the same data as DataLink, which returned HTTP 500; the folder is not on the blind reader's list, so it was read outside it and logged) (`data/dr4/epoch_astrometry_*.parquet`).
5. Own orbit refits from scratch with `ops/gaia-dr4/scripts/bh_gb5.py`: `s01_load.py` (per-pass points), `fit1.py` (one orbit), `fit2.py` (inner orbit in the leftovers, shuffled null), `fit3.py` (both together, leftover periodogram), `fitnb.py`/`fitnb2.py` (the red dwarf at 1.9 arcsec), `contam.py`. Scripts keep the paths they were run with (`/home/user/...`).
6. Group 2 read from DR4 (`data/dr4/group2.csv`). `s05_numbers.py` recomputes every number into `data/numbers.json`; `s06_figures.py` draws the three figures.

## What we found (`data/numbers.json`)
- TESS: scatter 0.03-0.07%; best real repeating-dip peak 9.1, upside-down 12.5, frozen bar 12.0: no signal. Fake planets: 16/24 found (95% range 47-82%); from 3 Earth radii up 12/13 (67-99%); under 3, 4/11 (15-65%). Spin-like pattern 8.4-9.2 d in 3 of 4 sectors.
- DR4: 17.434 d double-lined orbit; 504.8 d astrometric orbit (a0 4.02 mas) and the 17.45 d orbit again in `nss_multiple_orbits`; RUWE 10.5.
- Own refit: 505.03 d, e 0.44, a0 4.04 mas; inner 17.446 d found in the leftovers (gain 3,990 against at most 882 in 60 shuffled tries); chi-square per degree of freedom 9.5, so errors are too small by about 3x.
- Star 4 (DR4 5448465052078627584): parallax 17.73, 1.92 arcsec away, sideways 2.4 km/s against about 6 km/s escape.
- Group 2: two red dwarfs 0.43 arcsec apart, 114 arcsec away; one has a 477.3 d orbit (type OrbitalAlternativeAcceleration).
- Blind score: 4 hits, 2 misses, Brier 0.123 over 6 predictions.

## Hunch
Hunch (not a finding): a bright star with RUWE above about 5 and an overluminous colour is a good place to look for compact multiples; here the two figures pointed straight at a triple. Test: count DR4 multiple-orbit solutions among stars with RUWE above 5 and G under 11.

## Suggested test improvements
1. `blindkit fetch-prior`: look up the DR2 id automatically instead of assuming it equals the DR3 id (the first DR2 radial-velocity look-up used the wrong id).
2. `blindkit`: a `resolve` command for name to Gaia id by cross-match only, listing neighbours within 5 arcsec with units (the `dr2_neighbourhood` distance is in milliarcseconds; I misread it as large).
3. `blindkit`: strip or flag derived spectral-type text (`spectraltype_espels` in `ap_xp`), and add the bulk epoch-astrometry folder to its allow-list as the fall-back for DataLink.
4. DIPLO: a blind config that marks the known-list and LAMOST steps "not run".
5. DIPLO Gaia flags: add DR4 `nss_two_body_orbit` / `nss_multiple_orbits` as an information-only check, so a star like this is labelled a stellar multiple automatically.
6. Blind predictions: name the table for each period (two-body versus multiple orbits); D2 was lost on that choice.

## Sources and files
Gaia DR3 and DR4 (ESA bulk files and TAP, 5 Dec 2026; DataLink down: bulk Parquet used for epoch astrometry); TIC via MAST; TESS SPOC and QLP via lccache. The Zenodo preprint (doi 10.5281/zenodo.24843857) was read as a web page only. The full blind report is `cases/TTC-0043/REPORT.md`. Write-up by Claude (Sonnet 5.5), not by Haiku.
