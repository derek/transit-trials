# TTS-0242: Pulse third try, the same detector graded on stars Kepler had already checked

**Result: failed, and worse than the second try. Pulse flagged 28 of 300 Kepler-checked quiet stars (9.3%, 95% range 6.5-13.2%) against a mark of 5%, and missed both orbital-period marks; it passed two of the five marks.** Kepler watched these stars for four years and found no repeating variation in the quiet ones, so the idea behind this try (that Gaia's "quiet" labels caused the second try's failure) is not supported. Graded once on 8 Dec 2026 by [`scripts/grade.py`](scripts/grade.py) (unchanged from TTS-0239) against [`prereg/PREREGISTRATION.md`](prereg/PREREGISTRATION.md), pushed before the draw. Second try: [TTS-0239](../TTS-0239/README.md).

| Pass mark (unchanged) | Second try, Gaia labels (TTS-0239) | Third try, Kepler labels (95% range) | Verdict |
|---|---|---|---|
| B1: quiet stars flagged, at most 5% | 9 of 120 = 7.5% | 28 of 300 = 9.3% (6.5-13.2%) | **Failed** (bar: 15 stars) |
| B2: binaries found, at least 80% | 73 of 80 = 91% | 68 of 78 = 87% (78.0-92.9%) | Passed |
| B3 strict: right orbital period, at least 65% | 57 of 80 = 71% | 47 of 78 = 60% (49.2-70.4%) | **Failed** |
| B3 lenient: half, one or two times, at least 80% | 69 of 80 = 86% | 60 of 78 = 77% (66.4-84.9%) | **Failed** |
| B4: spotted stars called eclipse-like, at most 20% | 1 of 25 | 0 of 25 (0.0-13.3%) | Passed |

Two binaries were not measured (too little data) and are left out, as written. The detector was frozen: DIPLO commit `85fd7d9`, `calibration/variability_v1.yaml` sha256 `f638dda7...`, nothing tuned.

## By group (no marks)
| Group | Measured | Found | Right period (strict) | Right period (lenient) |
|---|---|---|---|---|
| Detached binaries | 39 | 31 (79%, 64-89%) | 20 (51%, 36-66%) | 26 (67%, 51-79%) |
| Contact-like binaries | 39 | 37 (95%, 83-99%) | 27 (69%, 54-81%) | 34 (87%, 73-94%) |
| Spotted stars | 25 | 8 (none called eclipse-like) | 3 | 3 |
| Quiet stars | 300 | 28 | | |

## The 28 flagged quiet stars (a description; the set is spent)
- **6 sit within 90 arcseconds of a known Kepler variable with a matching period.** TESS's pixels are 21 arcseconds wide, five times Kepler's, and the Kepler field is crowded, so the neighbour's light lands in the TESS light curve. The signal is real; it is not this star's.
- **11 are at 0.12-0.18 days.** Kepler's quiet list (McQuillan+2014) only searched 0.2-70 days, so it says nothing there. Several of these stars have neighbouring TIC numbers (one patch of sky), which also points to a shared neighbour.
- **17 of the 28 have folds that explain under 10% of the variation**: weak signals just over the chance level.
Overlaps between these three are allowed; each star is listed in `data/sealed/per_star.csv` (written after the totals).

## What this means
Pulse finds real binaries well (87%), but in fainter stars in a crowded field it also flags many stars whose light curve carries someone else's signal or a weak one, and its orbital periods are less reliable than on the brighter second-try stars. A quiet-star false-alarm rate of 5% has now failed on two independent answer keys (7.5% and 9.3%). The rate a Pulse result should carry is the worse one, until a fix passes.

## Suggested test improvements
- Check where the signal comes from: DIPLO's pixel tests can say whether a repeating signal is centred on the star or on a neighbour. A Pulse result should say "from this star" only when that check passes.
- Report a signal under 0.2 days or one that explains under 10% of the variation as "weak, unconfirmed".
- Grade the next try on stars with a crowding number from TESS-SPOC (CROWDSAP) reported, so the result can be split by crowding.

Renumbered from TTS-0240 on 8 Dec 2026 (other searches took TTS-0240 and TTS-0241 first); the pre-registration was pushed under the old folder name in commit edf2c8a.

Files: `scripts/` (draw.py, run_set.py, grade.py), `data/exclude_tics.csv` (stars of earlier Pulse sets), `data/sealed/` (inputs, key hash, raw results, grade.json, per_star.csv).
Catalogues: VizieR copy at vizier.cfa.harvard.edu (Strasbourg was down), NASA Exoplanet Archive (`keplerstellar`, `cumulative`), MAST TIC.
