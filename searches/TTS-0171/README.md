# TTS-0171: How many of our stars could have a dip measured in two colours? (colour-test feasibility)

**Result:** very few. Of 181 stars, **3 are colour-testable** (0.6% to 4.8%, 95% range): two eclipsing star pairs
(TTC-0001, TTC-0003) and Goliath (TTC-0023, a Vetted candidate with a 1.1% dip). **7 (1.9% to 7.8%)** show their dip
in both a blue and a red band at all (S/N 3 or more). **None of the 87 settled small-TOI planets** in the answer key's
development half is even seen in colour (under 3/87, 3.4%), so a colour test could not be calibrated on the answer
key with Gaia DR4 or ZTF today. Information only: no case changes tier, and this is a count, not a vetting test.

The idea (a real planet's dip is about the same depth in every colour; an eclipsing star's is not) came from an
outside astronomer. This is step 1 of the plan: stop if almost nothing is measurable. Almost nothing is.

## What was counted (rule written first)

`RULE.md` and `scripts/rule.py` were committed (8d6756d) before any light curve was fetched. In short, per band:
expected in-transit points N_in = epochs x dip length / period; depth S/N = depth / (scatter / sqrt(N_in)).
*Seen* = N_in >= 3 and S/N >= 3. *Colour-testable* = the same survey's blue AND red band both have N_in >= 3 and S/N >= 10.

Stars: the 25 cases with a period and depth in `case.yaml` (triple and quadruple cases without one are left out), plus
the 156 stars of the settled small-TOI answer key's **development half** (`dev_half(tic)`; the locked half was never
opened): 87 planets (confirmed or known) and 69 known false alarms.

## Numbers (`data/results.json`, `data/per_star.csv`)

| | cases (25) | answer-key planets (87) | answer-key false alarms (69) | all (181) |
|---|---|---|---|---|
| Gaia DR4: dip seen in some band | 6 | 0 | 9 | 15 (5.1-13.2%) |
| ZTF: dip seen in some band | 3 | 1 | 0 | 4 (0.9-5.5%) |
| Seen in both a blue and a red band (S/N 3+) | 5 | 0 | 2 | 7 (1.9-7.8%) |
| **Colour-testable (S/N 10+ in both)** | **3** (4-30%) | **0** (under 3.4%) | **0** (under 4.3%) | **3 (0.6-4.8%)** |

All 3 testable stars are Gaia (BP and RP); none is testable with ZTF. Their expected blue/red depth-ratio error is
about 1% (TTC-0003, a 37% eclipse) to 9-10% (TTC-0001, Goliath): fine for a 40% eclipse versus a planet's few-percent
colour change, not fine for the shifts limb darkening alone makes. Wilson 95% ranges; the group ranges are wide
because the groups are small.

Why so few: Gaia DR4 has only ~73 epochs per star (median) over 5.5 years, so a 2-hour dip every few days catches 0 to 6
points. Half the answer-key stars have dips near 1,000 ppm, while Gaia's per-epoch noise at G 12-14 is a few
thousand ppm. ZTF has more epochs but nothing for 58 stars south of Dec -30.5, and nothing at all (no light
curve for the target within 3 arcsec) for 80 of the 123 northern stars; these are mostly bright stars (median TESS
mag 9.8, against 11.9 for the 43 that matched), which ZTF saturates. Not checked star by star. Gaia DR4 epoch photometry existed for all 181.

## Sources, and what failed

- Gaia DR4 epoch photometry: **ESA's bulk Parquet files**, read by HTTP range (same region rule as TTS-0151). ESA's
  DataLink returned 500 or no answer on 4 Dec. All 181 read; none unmeasured. DR4 ids via TAP (`lccache.gaia_dr4_for_tic`).
- ZTF: IRSA light-curve API, answered for all 123 northern stars (80 returned no object: counted as no data, not a pass).
- TIC (position, size, mass, magnitude): MAST via `lccache`.

## Caveats

- Counts what *could* be tested, using the expected number of in-transit epochs; the actual dates of Gaia's epochs
  against each star's ephemeris were not checked (TOI ephemerides projected back to 2014-2020 would smear). It
  assumes the listed depth is undiluted and the dip is the same all over the 5.5 years.
- Variability stays in the noise, which makes the count conservative for spotted or pulsating stars. Depth for
  answer-key stars is from the TOI planet radius and our star radius; two stars had no radius (no dip length: unmeasured, counted not testable).
- The TOI list's own false alarms are the "false alarm" group; no upside-down control applies to a count.
- Nothing was tuned on any star; thresholds are those committed first. No verdicts-table rows (not a vetting test).

## Reproduce

`scripts/stars.py` -> `fetch_gaia.py` (needs ESA's `_data_file_sizes.txt` for EpochPhotometry saved as `/tmp/w/sizes.txt`)
-> `fetch_ztf.py` -> `analyse.py`. Raw per-star light curves are in `data/gaia/` and `data/ztf/` (small).

## Goliath colour check (added 4 Dec 2026, information only)

Goliath (TTC-0023, TIC 93622019) was the one candidate of the three colour-testable stars (the other two are eclipsing
pairs). `scripts/goliath_colour.py` folds Gaia DR4's epochs on the TESS ephemeris (period 2.1238877 +- 0.0000016 d, so
the mid-time drifts under 3 minutes back to 2014-2020) and measures the dip with 11 in-transit epochs per band:

| Gaia band | depth (ppm) | S/N (random-phase null) |
|---|---|---|
| G | 11,615 | 37 |
| BP (blue) | 11,456 | 12 |
| RP (red) | 11,429 | 16 |

Blue over red depth is **1.00 +- 0.10**, and TESS's own red-ish depth is 10,760. So the dip is the same depth in every colour
within about 10%, as for a planet, and is there at the predicted time in data TESS never used. This is consistent with
Goliath's current tier but cannot raise it: an eclipsing pair of near-equal stars is also colourless, and 10% precision
cannot see the few-percent shifts that separate most cases. The first run of the script clipped the deep in-transit points
themselves (G kept 0 in-transit epochs); the clip was changed to act outside the transit only, and that fix was made
before the numbers above were seen. Not a vetting test, nothing registered; tier unchanged. Output: `data/goliath_colour.json`.

## Stacking check (4 Dec 2026; rule in `STACK_RULE.md`, committed before it ran)

Folding every answer-key star on its TOI ephemeris and stacking blue (BP) and red (RP) depths, as a fraction of each star's
expected depth: **neither group is detected, so the colour ratio is unmeasured.** Planets (58 of 87 stars usable): RP stack
1.5 +- 0.8 of expected depth against a random-phase scatter of 0.9, short of the 3x bar; the 5 heaviest stars hold 66% of the
weight. False alarms (64 of 69): RP stack -0.3 (no dip at all; their listed depths are nominal). So with Gaia DR4 the 87 known
planets cannot even be stacked into a detection, let alone a colour. Output: `data/stack.json`, `scripts/stack.py`.

## Suggested test improvements

A colour test would only help for dips of about 1% or more on stars brighter than G ~ 13 until a survey with many more
epochs (Rubin, years from now) exists. For smaller TESS planets it would be unmeasured almost every time.
