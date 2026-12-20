# EBLM J0629-67's third star: first orbit from eclipse timing (28 Nov 2026)

**Result:** the third star in EBLM J0629-67, TIC 167208380 circles the eclipsing pair every
**907 days** (905.7 to 907.6, 95% range) on an oval orbit (eccentricity 0.51 to 0.53), and weighs about
**0.83 Suns** (0.76 to 0.88). Each close pass, about every 2.5 years, gives the pair's orbit a kick: that is
what makes the eclipses jump by more than an hour within a few months. One gravity model of three stars fits all
44 main eclipses from 2018 to 2026 to about a minute and the 19 shallow second eclipses within their errors.
A fit made from scratch without the 2025 data forecast the 2025 eclipses to within 12 minutes (a straight
line from 2023 was off by up to 96). This is a model of TESS timing only; nobody has seen the third star.
Plain-language version: [`../REPORT.md`](../REPORT.md). Gaia DR4 forecasts: `case.yaml` predictions P2 and P3.

Numbers below are recomputed from the files in `data/` (named next to each). Times are BTJD = BJD(TDB) - 2457000.

## What was done, in order

| Step | Script | Output |
|---|---|---|
| 1 | `getlc.py` | every TESS light curve through `lccache`: 2-minute SPOC (24 sectors, 2020-26), TESS-SPOC full-frame (29 sectors incl. 2018-19 at 30 min) and QLP (35). archive.stsci.edu reset connections on 28 Nov, so file URLs go through MAST's download service |
| 2 | `shape.py` | eclipse shape from the stacked 2-minute eclipses (`data/shape.json`): a grazing eclipse, 4.9% deep, 6.8 h long |
| 3 | `timing.py` | every main eclipse timed in every pipeline (`data/eclipse_times_all.csv`): limb-darkened shape, free mid-time and impact parameter b, straight-line baseline, 3 passes each centred on the eclipse's own last estimate; first guess from the neighbouring eclipse, so 2-hour shifts are followed. `timing.py 1.6` repeats it with a wider window (`eclipse_times_all_win1.6.csv`) |
| 4 | `period_check.py` | odd/even and second-dip check (`data/period_check.json`), before using the times |
| 5 | `timing_sec.py` | the second eclipse, found in step 4, timed the same way with a trapezoid shape (`eclipse_times_sec_all.csv`, `shape_sec.json`) |
| 6 | `data.py`, `data_sec.py` | one time per eclipse for the fit (`fit_data.csv`, `fit_data_sec.csv`): 2-minute first, else full-frame, else QLP; the spread between pipelines is added to each error. Second eclipses only with signal-to-noise 7 or more |
| 7 | `dyn.py` | the model: three point masses in rebound (WHFast, 0.05-0.1 d steps; 0.1 d differs from 0.02 d by 0.2 min), each eclipse found as the moment of closest approach on the sky, plus light travel time across the outer orbit |
| 8 | `fit.py`, `fit2.py`, `broad.py`, `short.py` | least-squares fits from many random starts (`multistart_summary.csv`), best fit `best_fit.json` |
| 9 | `mcmc.py` | error ranges (`posterior_samples_thinned.csv`, 2,000 of 64,000 samples) |
| 10 | `holdout_eval.py` | forecast of the 2025 eclipses from a fit made from scratch without them (`holdout.json`) |
| 11 | `sens.py` | sensitivity tests started away from the best fit (`sensitivity.csv`, forecasts in `variant_forecasts.csv`) |
| 12 | `inject.py`, `inject_ms.py`, `inject_polish.py` | planted fake orbits (`injection.csv`, `inj_C_polished.json`; from-scratch rows in `multistart_summary.csv`) |
| 13 | `analyze.py`, `gaia_dr3_check.py`, `light.py` | comparisons with the 2017 velocity orbit and Gaia DR3 (`variants_checks.json`) |
| 14 | `forecast.py`, `longterm.py`, `fig_oc.py` | Gaia DR4 forecasts and eclipse times 2026-29 (`forecast.json`, `forecast_eclipses_2026_2029.csv`, `forecast_gaia_looks.csv`), a 10,000-year stability run (`longterm.json`), the figure |

Set `JIT_WORK` to a scratch folder (it holds `lc_all.pkl` and `out/`); copy `data/*` into `$JIT_WORK/out/` to
re-run later steps without re-timing. `LCCACHE_DIR` points at the folder holding `lccache.py` (the project's
shared-data folder, or this repo's `tools/`).

## Results of each check

**Period check (step 4).** Odd and even eclipses have the same depth (4.78% and 4.61%, 0.8 sigma apart), so the
18.32-day period is not doubled; it is also the period of the 2017 velocity orbit. Folding at that period
shows a second eclipse at phase 0.438, 0.16% deep in a coarse fold (28 sigma) and about 0.34% in the fitted
shape: the red dwarf passing behind the F star. It sits off phase 0.5 because the inner orbit is oval.
Nothing at phase 0.5.

**The fit (steps 7-8).** 13 free numbers (inner orbit: period, time, eccentricity and its direction, tilt;
third star: mass, period, time of closest approach, eccentricity and direction, tilt, node; and a scale
for b). Star masses fixed at Triaud et al. (2017): F star 1.45, red dwarf 0.432 Suns. Best fit chi-square 85.0
for 108 numbers (44 main times, 19 second times, 44 b values, 1 prior). Main-eclipse residuals: 41 of 44 under
2.6 min; the other three are 4.5 min, 7.1 min (2023, where the pipelines disagree by 9 min) and 8.1 min (a
2018 30-minute point).

**Search for other answers.** Outer periods from 70 to 3,000 days were tried from random starts:
- 100 starts in 380-500 d and 750-1,000 d (times and b only): best near 431 d (half of 907) chi-square 8,674.
- 60 starts over 70-3,000 d (27 broke the model at once: unstable or lost eclipses). Best away from 907 d:
  4,588 (1,200-2,000 d), against 124 at 907 d in the same quick fit.
- 40 stable starts at 90-450 d with round orbits: best 3,640.

Every good fit landed at 906-909 d. A second, poorer family (0.43 Suns, e 0.58) sits 12-20 chi-square higher.

**Error ranges (step 9).** emcee, 32 walkers x 3,000 steps, first 1,000 dropped. Autocorrelation times are 170-275
steps, so about 8 of them remain; the two halves agree (third-star mass 0.836 vs 0.838, period 907.09 vs
907.10 d). 95% ranges: outer period 905.7-907.6 d, eccentricity 0.514-0.533, third-star mass 0.76-0.88 Suns,
outer tilt to the sky 111.7-115.1 deg, separation 2.56 AU.

**Hold-out (step 10).** A fit from scratch (36 random starts, outer period 300-2,000 d) using only data before
2025 found the same orbit (907.1 d, e 0.51, 0.72 Suns), then forecast the nine 2025 main eclipses: off by
-12.2 to +1.6 min (rms 6.2), all nine inside its own 95% forecast range (+-6 to 13 min). The 2025 eclipses
move by about 100 min against a fixed schedule; a straight line through 2023 misses them by up to 96 min (rms 64). The four 2025 second
eclipses: off by -2 to -22 min against errors of 6-10 min.

**Sensitivity (step 11)**, each refit started away from the best fit (third-star mass x1.3, period +15 d,
eccentricity -0.08, tilts +8 and +10 deg); all moved back, none counts as unmeasured:

| Change | Outer period (d) | e | Third star (Suns) |
|---|---|---|---|
| none (moved start only) | 907.05 | 0.524 | 0.84 |
| F star 1.34 / 1.56 Suns | 907.05 / 907.06 | 0.523 / 0.525 | 0.79 / 0.88 |
| red dwarf 0.372 / 0.492 Suns | 907.01 / 907.09 | 0.523 / 0.525 | 0.82 / 0.86 |
| times only (no b values) | 907.05 | 0.529 | 0.82 |
| no second eclipses | 907.20 | 0.535 | 0.83 |
| no 2018-19 (30-minute) eclipses | 907.04 | 0.521 | 0.84 |
| eclipse times re-measured, wider window | 907.03 | 0.522 | 0.83 |

The third star's mass mostly follows the F star's mass (about 0.45 x its change).

**Planted orbits (step 12).** (A) Fake times from the best fit, three noise draws, fitted from the moved
start: period 906.5-908.0 d, e 0.515-0.518, mass 0.76-0.85 (planted 907.05, 0.524, 0.834). (B) A different
orbit, 700 d, e 0.35, 0.5 Suns, found from scratch with the same recipe: 700.6 d, 0.35, 0.49 (3 of 42 starts
reached it, chi-square 81 for 108). (C) A longer, rounder orbit, 1,300 d, e 0.2, 1.0 Suns: 12 starts got no
closer than 1,338 d, e 0.25, 0.90 Suns, with chi-square 410 for 108, so that fit is visibly wrong. Orbits
much longer than the gaps between TESS seasons are harder to pin down; EBLM J0629-67's real fit (chi-square 85 for
108) has no such warning sign. As a control, fits to the plant B and C data started from EBLM J0629-67's real answer
ended at chi-square 8,779 and 5,818: one orbit cannot pass for another on these dates (`injection.csv`).

**The 2017 velocity orbit (not used in the fit).** Triaud et al. (2017, CORALIE, 2008-16) found inner
eccentricity 0.116 +- 0.025 and angle 140 +- 8 deg. The model gives 0.13 (0.12-0.15 across the tests above) and
134 deg (127-143) for those years. Their period, 18.2903 +- 0.0086 d, is 3 of its errors shorter than the
model's average eclipse spacing then (18.316 d); their fit added a cubic drift for the unknown third star,
which can pull the period. Not resolved here.

**Gaia DR3 (not used in the fit).** Gaia's speed orbit (2014-17): period 18.327 +- 0.006 d (model 18.316),
eccentricity 0.32 +- 0.06 and angle 166 +- 9 deg (model 0.14 and 129). Gaia fitted one orbit and ignored the
third star's 10 km/s swing, which can bias both; we note the difference and do not explain it away.
Gaia's curved-path solution (Acceleration9): projecting the model's light centre on Gaia's scan directions
at the 54 predicted looks (GOST) and fitting the same curve gives, for the best orientation on the sky,
acceleration 0.62 mas/yr^2 (Gaia 0.98 +- 0.06) and jerk 5.5 mas/yr^3 (Gaia 4.7 +- 0.25): the right size and
direction, but not a match within Gaia's errors (chi-square 53 for 4 numbers). Our simulation uses
equal-weight look times, not Gaia's real per-CCD data, so this is counted as consistent in size only.

**Stability.** 10,000 years with WHFast: the inner orbit stays 0.168 AU, the outer 2.558-2.571 AU with
e 0.522-0.526 (`longterm.json`). The pair's orbit slowly turns, so its eclipses deepen now and will stop in
some decades; when depends on the tilt numbers flagged below, so no date is quoted.

**Gaia DR4 snapshots.** None of Gaia's 96 predicted DR4 looks (2014-20) falls inside a main eclipse. The
model carries the eclipse times back to 2014 to within 1-7 min (95%), and the closest look, 4 Dec 2014 00:06
UTC, is 3.0 h from mid-eclipse, just outside that year's shorter, more grazing eclipse
(`forecast_gaia_looks.csv`). The Gaia snapshot dip test N6 therefore stays *unmeasured* for EBLM J0629-67, now
because Gaia never looked during an eclipse rather than because the timing was too uncertain.

## Assumptions and limits

- **Point masses, Newtonian gravity.** Tides and relativity are far too slow to matter over 8 years.
- **Star masses** from Triaud et al. (2017); their effect is the sensitivity rows above.
- **The b values** come from a fixed-shape fit, so the model maps sky separation to b with one free scale and
  a prior from the F star's size (1.88 +- 0.10 Suns' radii: TIC 1.82, Gaia FLAME 1.94). The data pull the
  scale to 0.48 against a prior of 0.755 +- 0.08, and the best fit then puts the pair's orbit at 84.5 deg
  to the sky, which with these star sizes would be slightly too tilted to eclipse at all. So the inner tilt,
  the tilt between the two orbits (about 30 deg in the fit) and when the eclipses stop are not trusted.
  Period, eccentricity, mass, timing and the Gaia forecasts barely move when the b values are dropped
  (sensitivity table). A full light-curve model (as for TIC 300560295, TTC-0006) is the fix.
- **Third star's light** for the Gaia light-centre forecast: taken as an ordinary K dwarf, 2.7-8.3% of Gaia's
  light (`light.py`, an approximate dwarf sequence with +-0.4 mag). If it were dark (or a white dwarf) the
  light centre's loop would be about 1.16 mas instead of 0.98.
- **Errors** of each eclipse time from the fit, scaled up when its reduced chi-square exceeds 1, plus the
  spread between pipelines. Best fit reduced chi-square about 0.9, so no further scaling.
- **Not used:** full-frame-only sectors 27, 30, 31, 37, 90 and 95 (no pipeline light curve; TESScut photometry
  could add about 8 eclipses), WASP (no data at this position in the public archive), ASAS-3 (eclipse too
  shallow for its precision). TESS has not observed the star since sector 98 (Dec 2025).
