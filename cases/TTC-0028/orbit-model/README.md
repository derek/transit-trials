# HD 160861's third star: an orbit from eclipse timing, and forecasts for Gaia DR4 (29 Nov 2026)

**Result:** the third star in HD 160861, TIC 233193944 circles the eclipsing pair on a very oval orbit
of about **3,170 days** (8.7 years; 2,950 to 3,460, 95% range; eccentricity 0.69 to 0.75). TESS has seen one
close pass, in about November 2023 (28 October to 5 November): before it the eclipses drifted steadily, and
within a year and a half they moved back by 10 minutes. The third star weighs at least **0.35 to 0.39 Suns**
for a pair of 1.75 to 2.05 Suns, and gives under 1% of the light. Gaia DR3's curved path is re-made well by
somewhat shorter orbits (about **2,700 to 2,750 days**) that the eclipse times like a little less: a mild
tension that Gaia DR4 should settle. A hold-out fit on the eclipses before mid-2023 could not forecast the jump,
because those data hold no curve at all. Forecasts for Gaia DR4, written before its release on 2 Dec 2026, are
in [`../case.yaml`](../case.yaml) (predictions P1 and P2).

The scripts are shared with TIC 237290473 and live in
[`../../TTC-0026/orbit-model/scripts/`](../../TTC-0026/orbit-model/scripts/); the order of the steps is in
[`../../TTC-0026/orbit-model/README.md`](../../TTC-0026/orbit-model/README.md). Run each with `beacon`. Every
number below is in `data/headline.json` (from `collect.py`) or the file named. Ranges are 95%.

## HD 160861 in numbers

- **Period check** (`period_check.json`): odd and even eclipses both 6.34% deep (0.02 sigma apart); a 0.49%
  deep second eclipse sits between them. The 2.5055407-day period stands; it is also the 1976 velocity orbit's.
- **The pair** (`shape.json`): an F star of about 1.63 solar radii and a red dwarf of about 0.44, tilted 82.3
  degrees. With the 1976 velocity swing (45 km/s, SB9) and an F star of 1.46 Suns (typical for its type, not
  measured), the red dwarf weighs about 0.44 Suns: the pair is about 1.9 Suns, not the 2.1-2.8 the search
  assumed. Extra light up to about 10-15% fits the eclipse shape.
- **Eclipse times** (`eclipse_times.csv`): 576 (296 deeper, median error 0.064 minutes; 280 shallower, 0.83
  minutes), July 2019 to December 2024; the 2019-20 sectors from 30-minute full-frame images.
- **Orbit** (`fit_full.json`): period 3,170 days (2,953-3,457), eccentricity 0.717 (0.689-0.748), swing 7.50
  minutes (7.08-8.06), so the pair's orbit around the centre of mass is 0.90 AU (0.85-0.97) x the sine of the
  tilt and the mass function 0.0098 Suns. Fit score 780 for 568 degrees of freedom; extra error 0.03 minutes. A
  fixed schedule scores 736,156 and a steadily changing period 48,326.
- **Closest passes:** 1 November 2023 (28 October-5 November); the one before, 26 February 2015 (May 2014 to
  October 2015), inside Gaia's 2014-2017 DR3 window; the next in July 2032.
- **The third star's own pull** on the pair would shift the eclipses by about 0.2 minutes (analytic estimate,
  third star 16% of the mass), larger than the 0.064-minute errors of the deeper eclipses. The light-travel model
  leaves it out, which may bias the period a little; a full three-star model is the next step if DR4 disagrees.
- **Hold-out** (`holdout.json`): from the 394 eclipses before mid-2023 the fit found almost nothing: against a
  straight schedule those eclipses scatter by only 0.2 minutes (score 650 for a straight line against 491 for
  the best orbit), so the forecast missed the 2023-24 jump (rms 7.8 minutes, none of 11 sectors inside its
  range). The test had no power here: all the curve is in the held-out year.
- **Gaia DR3 back-check** (`gaia_forecast.json`, `gaia_dr3_period_scan.csv`): DR3 published a second-order
  solution (Acceleration9, RUWE 5.9): acceleration 5.66 milliarcseconds per year squared, jerk 16.5, 12.6 degrees
  apart; Kervella et al. (2022) add the Hipparcos-to-Gaia speed change, 2.60 ± 0.08 km/s. None of the timing
  fit's draws re-make all four within 15% (average match 0.000, ordinary and dark third star alike). Refitting
  the timing with the period held fixed from 2,500 to 3,700 days: Gaia's numbers are matched at 2,700 days (Gaia
  score 2.6) and 2,750 (3.9), where the timing score is worse by 24 and 17; at the timing's best 3,150 days the
  Gaia score is 85. With the previous close pass inside DR3's window, Gaia's numbers swing quickly with the
  period, and our simulation is not Gaia's full pipeline, so this is a tension, not a contradiction.
- **Forecast for Gaia DR4** (P1): the third star gives almost no light, so the light centre follows the pair:
  half the loop's long axis times the sine of the tilt is 0.85-0.97 AU x 9.717 milliarcseconds per AU = 8.3-9.4
  milliarcseconds from the timing alone, 7.6-9.4 over 2,650-3,460 days. DR4's 86 look times cover about two
  thirds of a turn, including the 2015-16 close pass.
- **Forecast for velocities** (P2): the pair's average speed swings 4.30-4.62 km/s either side (8.6 to 9.2 from
  lowest to highest), mostly near each close pass.

## Not measured, and limits

- The F star's mass (assumed 1.46 Suns) and so the pair's; the minimum mass scales with them.
- The third star's direct pull (see above); no three-star gravity model yet.
- TESS has not observed the star since December 2024; the timing forecast to 2030 is in `forecast_timing.csv`
  (peak about 5.7 minutes late around 2026.0).
- The 1919-1976 velocities were not used or compared.

`provenance.json` (written with `tools/provenance.py`) lists the code version, inputs and packages.
