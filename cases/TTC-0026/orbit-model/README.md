# TIC 237290473's third star: an orbit from eclipse timing, and forecasts for Gaia DR4 (29 Nov 2026)

**Result:** the third star in TIC 237290473 circles the eclipsing pair every **1,338 days** (3.66
years; 1,329 to 1,347, 95% range) on a slightly oval orbit (eccentricity 0.27 to 0.32). The light-travel swing is
±7.64 minutes, so the third star weighs at least **0.50 to 0.61 Suns** for a pair of 1.0 to 1.35 Suns (not
weighed). Re-making Gaia DR3's curved path from this orbit matches what Gaia measured if the third star is an
ordinary small star giving 16 to 51% of the light; a dark third star (a white dwarf, say) never matches. A fit
made from scratch on the eclipses before mid-2023 picked a shorter orbit (840 days) and **missed** the 2023-24
eclipses by about 25 minutes, so the orbit rests on the full 2020-2024 data. Forecasts for Gaia DR4, written
before its release on 2 Dec 2026, are in [`../case.yaml`](../case.yaml) (prediction P1).

The same scripts were run for **HD 160861** (HD 160861, TIC 233193944): results in
[`../../TTC-0028/orbit-model/README.md`](../../TTC-0028/orbit-model/README.md).

Numbers below are recomputed from the files in `data/` (all of them gathered in `data/headline.json` by
`collect.py`). Times are BTJD = BJD(TDB) - 2457000. Ranges are 95% unless named otherwise.

## What was done, in order

Run from `scripts/`, with `T3_WORK` set to a scratch folder for the light curves (about 15 MB per star, not
committed): `T3_WORK=/tmp/t3 python3 getlc.py waltz`, and so on. Each script takes `waltz` or `beacon`.

| Step | Script | Output (in each star's `orbit-model/data/`) |
|---|---|---|
| 1 | `getlc.py` | every TESS light curve through `lccache`: 2-minute SPOC first, then TESS-SPOC full-frame (HD 160861's 2019-20 sectors at 30 minutes), QLP only if nothing else (`lightcurve_sources.json`). TIC 237290473: 25 sectors; HD 160861: 28 plus 6 full-frame. No sector after 86 (Dec 2024) exists for either star |
| 2 | `times.py` | the period check first (`period_check.json`: odd against even eclipse depths, and the second eclipse's phase), then a template of each kind of eclipse from the 2-minute data (`template_main.csv`, `template_second.csv`) and one time per eclipse (`eclipse_times.csv`): free time shift, depth scale and straight baseline; 30-minute data smeared by the exposure; two passes; points more than 5 scatters from a running median dropped |
| 3 | `fit.py` | the light-travel orbit (`ltte.py`, the Irwin model) fitted to every time: schedule, offset of the second eclipses, outer period, closest-pass time, swing, eccentricity and angle, plus an extra error term. Least squares from 40 starting periods x 36 starts, then emcee (40 walkers, 6,000 steps). Also a fixed schedule and a steadily changing period (`fit_full.json`, `posterior_full.csv`) |
| 4 | `fit.py --before 3100 --tag holdout`, `holdout_eval.py` | hold-out: the same fit from scratch on the eclipses before BTJD 3100 (mid-2023) only, scored on the later ones (`fit_holdout.json`, `posterior_holdout.csv`, `holdout.json`) |
| 5 | `shape.py` | two-sphere eclipse model fitted to the templates, with extra light held at 0 to 0.8 (`shape.json`) |
| 6 | `gaia.py` | Gaia DR3 back-check and DR4 forecast (`gaia_forecast.json`); `gaia_p2scan.py` for HD 160861 (`gaia_dr3_period_scan.csv`). Gaia's look times and scan angles from GOST (`gost_looks_waltz_beacon.csv`) |
| 7 | `figs.py` | `figures/timing_model.png`, and the timing forecast to 2030 (`forecast_timing.csv`, against the schedule in `forecast_schedule.json`) |
| 8 | `make_sim.py` | the orbit player's data (`../orbit-sim.json`, `best_fit_named.json`) |
| 9 | `collect.py` | every quoted number (`headline.json`) |
| 10 | `record.py` | one row per test in the shared verdicts table |

## TIC 237290473 in numbers

- **Period check** (`period_check.json`): odd and even eclipses 23.74% and 23.72% deep (0.15 sigma apart); a
  different, 7% deep eclipse sits between them. The 0.8324161-day period stands.
- **Eclipse times** (`eclipse_times.csv`): 1,262 (648 deeper, median error 0.35 minutes; 614 shallower, 1.38
  minutes), April 2020 to December 2024.
- **Orbit** (`fit_full.json`, `headline.json`): period 1,338 days (1,329-1,347), eccentricity 0.297
  (0.273-0.322), swing 7.64 minutes (7.57-7.71), so the pair's orbit around the centre of mass is 0.919 AU x the
  sine of the tilt and the mass function is 0.058 Suns. Fit score 2,156 for 1,254 degrees of freedom before the
  extra error term, which comes out at 0.40 minutes (0.36-0.44): about what starspots give on cool stars, and
  seen in both kinds of eclipse. A fixed schedule scores 206,331 and a steadily changing period 56,001.
- **Closest passes** of the third star: 25 June 2023 (3 June-18 July), 27 October 2019, 27 February 2016;
  next 22 February 2027.
- **Third star's minimum mass:** 0.50-0.52 Suns for a 1.0-Sun pair, 0.60-0.61 for a 1.35-Sun pair. The pair's mass
  is a guess from the TESS catalogue; nobody has weighed it.
- **The third star's own pull** on the pair would shift the eclipses by about 0.04 minutes (analytic estimate),
  far below the errors, so the light-travel model is enough. (An N-body check was started and dropped: its axis
  conventions did not match the light-travel model's in time, and the estimate shows it is not needed here.)
- **Eclipse shape** (`shape.json`): star sizes 0.82 and 0.44 solar radii for the assumed masses (0.75 and 0.42 Suns), tilt 85 degrees. Extra
  light from 0 to 50% fits equally well, so the shape says nothing about the third star's light.
- **Hold-out** (`holdout.json`): missed. From the 776 eclipses before mid-2023 the fit chose 840 days (810-910)
  with a 2.4-minute swing; it fits those data better than the full orbit does (score 1,067 against 1,272), but
  forecasts the 486 later eclipses about 25 minutes wrong (none of 10 sectors inside its range). The early data
  hold one peak of the cycle; the second peak, in 2024, is what fixes the 3.66-year orbit. Read with the extra
  0.4-minute scatter, this says the quoted ranges may be too narrow. Gaia DR4 is the independent check.
- **Gaia DR3 back-check** (`gaia_forecast.json`): DR3 published an acceleration solution (Acceleration7, RUWE
  2.2) with a curvature of 2.09 milliarcseconds per year squared. For 80,000 draws of orbit, tilt, sky turn and
  pair mass, we simulated the light centre's track at Gaia's 39 DR3 look times along its scan angles and fitted
  Gaia's model. With an ordinary third star (its light from a main-sequence table and the system's Gaia
  brightness) the simulated curvature is 1.5 to 2.7, around the measured 2.09: average match 0.13. With a dark one
  the light centre swings 2.4 milliarcseconds and every draw curves at about twice Gaia's value: match 0.000.
- **Forecast for Gaia DR4** (P1): the light centre's loop is 0.69-1.29 milliarcseconds (half the long axis;
  most likely 0.98), tilt 59-89 degrees (or the mirror image), third star 0.54-0.65 Suns giving 16-51% of the
  light. DR4's 83 look times span 1.5 turns of the orbit.

## Not measured, and limits

- The pair's masses (no spectrum); the minimum mass scales with them.
- Whether the shallower eclipse sits exactly at half phase (the timing measures how each kind of eclipse moves,
  not where its template is centred; the 0.507 offset in `fit_full.json` is tied to the template).
- TESS has not observed either star since December 2024; the timing forecast to 2030 is in `forecast_timing.csv`.

`provenance.json` (written with `tools/provenance.py`) lists the code version, inputs and packages.
