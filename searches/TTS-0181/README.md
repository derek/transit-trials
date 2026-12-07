# Carousel (TIC 300560295): our own fit to Gaia DR4's star positions agrees with the third-star orbit, with the tilt about 1 degree off

**Result: fitting an orbit ourselves to Gaia DR4's individual position measurements of Carousel gives a 5.76-year
orbit with a loop of 7.1 milliarcseconds, the same as the eclipse-timing forecast and as Gaia's own published orbit.
The tilt is the one number that misses: 109.3 degrees against a forecast of 108.0 to 108.9. Gaia's loop and distance also say
the bright star's speed swing must be at least about 10 km/s, which fits our forecast (11 to 12 km/s) and not Gaia's
own speed figure (8.5 km/s). Carousel's tier does not change.**

Run 5 December 2026 (06:45 UTC) by Claude (model `claude-sonnet-5-5`) for the project, as the hourly run for ledger line
B19. It is a one-star follow-up, not a sample search: there is no detection cutoff, no upside-down light-curve run and no
planted fakes. The topic intro and this text were written by hand (no Platform-credit draft this run).

## What we looked for (topic intro)

- **What:** Carousel ([TTC-0006](../../cases/TTC-0006/)) is a Sun-like star that has two cooler stars eclipsing each other
  next to it. Their eclipse times point to the pair circling the bright star every 5.8 years. Gaia DR4 (2 December 2026)
  published its own orbit for the star from the same sky positions we use here.
- **Why:** Gaia's orbit is one team's fit. Fitting the raw positions ourselves, from scratch and without looking at
  Gaia's answer, tells us whether the orbit is really in the data, and whether the one number that missed our forecast (the
  tilt) is Gaia's choice or the data's.
- **How:** Gaia measured the star's position along its scan direction on 81 passes, 2014-2020. We combine each pass's
  readings (66 passes had usable ones), fit a moving, orbiting star with the period free, and test the result by
  resampling the passes (150 times), by shuffling the leftover scatter among passes (100 copies, the control) and by
  leaving each year out in turn.

## What happened

1. **Data and source.** ESA's DataLink service did not answer (connection closed, three tries, 06:50 UTC), so the same
   Gaia DR4 table was read from ESA's bulk files (`cdn.gea.esac.esa.int/Gaia/gdr4/Golden_sample/EpochAstrometryGoldenSample`,
   region 9020, same data release). 81 passes; 15 had no reading Gaia used, leaving 66 (2014.9 to 2020.0, a little under
   one orbit). `data/dr4_epoch_astrometry_5268829762908402560.parquet` holds the rows.
2. **Orbit fitted from scratch** (`scripts/s02_fit.py`, the fitter in `ops/gaia-dr4/scripts/bh_gb5.py`; period and
   eccentricity free, never started from Gaia's answer). Weights use each reading's own error; Gaia's per-pass
   "excess noise" (1.97 mas, measured against a single-star path that ignores the orbit) was left out, because it makes
   the fit far too loose (chi-square 0.14 for 54 degrees of freedom); with it the answers barely move (below).

   | | Our fit (95% range from resampling) | Forecast from eclipse timing | Gaia's own orbit |
   |---|---|---|---|
   | period | 5.76 yr (5.61 to 5.86) | 5.79 to 5.85 | 5.67 +- 0.15 (positions only) |
   | loop (half long axis) | 7.09 mas (6.82 to 7.24) | 6.6 to 7.5 | 6.88 +- 0.29 |
   | eccentricity | 0.097 (0.090 to 0.109) | 0.080 to 0.094 | 0.093 |
   | tilt | **109.34 deg (109.11 to 109.74)** | **108.0 to 108.9** | 109.6 +- 0.4 |

   Chi-square 78 for 54 degrees of freedom (a little high). With Gaia's excess noise left in: period 5.73 yr, loop
   7.05 mas, tilt 109.41 deg (`data/fit_with_excess_noise.json`, `data/boot_with_excess_noise.json`).
3. **Is it really an orbit?** Yes: the orbit lowers chi-square from 494,150 to 78; the best of 100 shuffled copies
   improves by 218,238 against 494,072 for the real data (`data/boot_ccd_errors_only.json`).
4. **Does the tilt miss come from the period?** No. Fixing the period at the timing value (5.82 yr, 2,127 days) gives
   tilt 109.21 deg and loop 7.20 mas (`data/fit_ccd_errors_only.json`, `fixedP`).
5. **Leave one year out** (7 fits): period 1,954 to 2,141 days (the 2015-out fit is the low one), loop 6.47 to
   7.24 mas, tilt 109.12 to 109.62 deg; no single year drives the tilt.
6. **Speed swing.** The loop, the distance (parallax 4.02 mas, from the same fit) and the tilt fix how big the bright
   star's own circle is (`scripts/s04_compare.py`). A loop of 7.09 mas needs the bright star to swing by at least
   **10.1 km/s** if it gives 85.5% of Gaia's light (the share the case uses), 9.6 at 90% and 9.1 even at 95%. With the model's
   masses it comes out at 11.8 km/s (forecast 11.1 to 11.9). Gaia's own orbit has 8.5 +- 0.6 km/s.

## What it means

- **The orbit is in the data, and our fit agrees with Gaia's and with the forecast on period and loop size.** That adds
  an independent fit to a result that so far rested on Gaia's published solution. It uses the same measurements, so it
  is not independent data.
- **The tilt miss is real, not a quirk of Gaia's fit:** our fit puts it 0.2 to 1.4 degrees above the forecast range (the
  case page already counts it as outside, by 1 degree). Why is not known; the timing model's masses may be a little off.
- **The speed swing is where Gaia's numbers disagree with each other,** not with us: its own loop and distance need a swing of
  about 10 km/s or more, its speeds say 8.5. The case page's earlier suggestion (the eclipsing pair's spectral lines
  blend into the speed measurements and pull the swing down) fits this, but we did not test it.
- Following "when in doubt, downgrade", Carousel's tier and case page are unchanged. We did not add a case version:
  no headline number changed.

## Data and limits

- Sources: Gaia DR4 EpochAstrometryGoldenSample (ESA bulk Parquet files, read 5 Dec 2026 ~06:55 UTC; DataLink gave no
  reply); Gaia's orbit and the forecast are from `cases/TTC-0006/`.
- Data model worked out (also needed for Trinity's queued direct fit): each pass has 10 CCD readings. `obs_time_tcb` is
  nanoseconds since J2010.0, `obs_time_bary_corr` is a barycentric correction in nanoseconds, `scan_pos_angle` and
  `parallax_factor_al` are lists per reading, and `used_by_agis_al` marks the readings Gaia used.
  `scripts/s01_load.py` turns that into one point per pass.
- The fit treats the star's light centre as moving on one orbit (a single Thiele-Innes orbit) and does not use the eclipse
  timings; a joint fit with the timings (the rest of B19) is not done. Resampling errors cover the fit only, not any
  systematic error in Gaia's scan angles or times. Chi-square 78 for 54 dof means the errors are slightly underestimated.
- No tier cutoff, test or calibration file changed.

## Hunch

The tilt and the speed swing both come out different from what our three-star model says, and both point the same way:
the model's masses are probably a little too high. A smaller bright-star mass would shrink the speed swing and slightly change
the tilt. A joint fit of the timings and these positions, with the masses free, would test it. Hunch, not a finding.

## Suggested test improvements

none
