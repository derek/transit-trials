# Jitter (EBLM J0629-67, TIC 167208380): our own fit to Gaia DR4's star positions matches the 903-day third-star orbit, and says the third star gives about 4% of the light

**Result: fitting an orbit ourselves to Gaia DR4's individual position measurements of Jitter gives a 903-day orbit
(95% range 898 to 911) with an eccentricity of 0.53 and a loop of 0.98 milliarcseconds. That matches Gaia's own published
orbit (903.8 days, 0.525, 0.980) and sits next to the eclipse-timing model's 906 to 908 days, 0.51 to 0.53 and 0.88 to
1.04. The tilt, 115.96 degrees, is 0.9 degrees above the top of the model's range (111.7 to 115.1), but our own
resampling range (114.3 to 117.5) overlaps it. With the model's masses the loop size says the third star gives about 4%
of the system's light (2% to 7%), inside the 3 to 8% the model assumed. One warning: the fit's chi-square is 118 for 57
degrees of freedom, about twice what pure noise gives, so its error bars are probably too small. Jitter's tier does not
change.**

Run 5 December 2026 (08:40 UTC) by Claude (model `claude-sonnet-5-5`) for the project, as the hourly run for ledger line
B22 (taken ahead of the low-priority B16). It is a one-star follow-up, not a sample search: there is no detection cutoff,
no upside-down light-curve run and no planted fakes. The topic intro and this text were written by hand (no
Platform-credit draft this run). It reuses the method and scripts of [TTS-0182](../TTS-0182/) (Metronome) and
[TTS-0181](../TTS-0181/) (Carousel).

## What we looked for (topic intro)

- **What:** Jitter ([TTC-0004](../../cases/TTC-0004/)) is a pair of stars, a bright F star and a small red dwarf, that eclipse
  each other every 18.3 days. The eclipses arrive early and late on a 907-day cycle, which we read as a third star of
  about 0.83 Suns pulling the pair around. Gaia DR4 (2 December 2026) published its own orbit for the star.
- **Why:** Gaia's orbit is one team's fit. Fitting the raw positions ourselves, from scratch and without looking at
  Gaia's answer, shows whether the orbit is really in the data. The size of the loop also says how much light the third
  star gives, which the eclipses could not tell us. It is also the third and last triple star with a Gaia orbit, so it
  tests the earlier hunch that the timing models' tilts run a little low.
- **How:** Gaia measured the star's position along its scan direction on 92 passes, 2014-2020. We combine each pass's
  readings (69 passes had usable ones), fit a moving, orbiting star with the period free, and test the result by
  resampling the passes (150 times), by shuffling the leftover scatter among passes (100 copies, the control) and by
  leaving each year out in turn.

## What happened

1. **Data and source.** The Gaia DR4 table was read from ESA's bulk files
   (`cdn.gea.esac.esa.int/Gaia/gdr4/Golden_sample/EpochAstrometryGoldenSample`, region 9022, file `_007`, same data
   release; ESA's DataLink service was not tried because it gave no reply on earlier runs). 92 passes; 23 had no reading
   Gaia used, leaving 69 (2014.9 to 2020.0, about 2.2 orbits). `data/dr4_epoch_astrometry_5283302527088185344.parquet`
   holds the rows.
2. **Orbit fitted from scratch** (`scripts/s02_fit.py`, the fitter in `ops/gaia-dr4/scripts/bh_gb5.py`; period and
   eccentricity free, never started from Gaia's answer). Weights use each reading's own error; Gaia's per-pass
   "excess noise" (0.51 mas) was left out, as for Carousel and Metronome; with it the answers barely move (below).

   | | Our fit (95% range from resampling) | Three-star timing model (range) | Gaia's own orbit |
   |---|---|---|---|
   | period | 903.1 d (898.1 to 911.1) | 905.7 to 907.6 (907 likeliest) | 903.8 +- 2.5 |
   | eccentricity | 0.529 (0.477 to 0.588) | 0.514 to 0.533 | 0.525 +- 0.024 |
   | loop (half long axis) | 0.982 mas (0.956 to 1.026) | 0.88 to 1.04 (0.98 likeliest) | 0.980 +- 0.015 |
   | tilt | 115.96 deg (114.26 to 117.51) | 111.7 to 115.1 (113.1 likeliest) | 115.9 +- 0.8 |

   With Gaia's excess noise left in: period 903.0 d, loop 0.983 mas, tilt 115.76 deg, chi-square 2.9
   (`data/fit_with_excess_noise.json`); that treatment is far too loose, as it was for the other two stars.
3. **Is it really an orbit?** Yes: the orbit lowers chi-square from 24,538 to 118, and the best of 100 shuffled copies
   improves by 10,311 against 24,420 for the real data (`data/boot_ccd_errors_only.json`).
4. **Period tied to the timing value.** Fixing the period at 907.0 days (the timing model's likeliest) gives loop 0.978 mas,
   tilt 115.81 deg, chi-square 123.5 against 117.8 free; 917 days is clearly worse (188). The data prefer 903 to 907, but
   not by much (`data/fit_ccd_errors_only.json`, `fixedP`).
5. **Leave one year out** (7 fits): period 902.0 to 910.5 d (only dropping 2018 moves it, to 910.5), loop 0.971 to 0.988
   mas, tilt 114.89 to 116.49 deg. No single year drives the loop or the tilt.
6. **How much light does the third star give?** The photocentre loop equals the orbit's size times (third star's mass
   share minus its light share). With the three-star model's masses (third star 0.83 Suns, F star 1.45 +- 0.1 assumed,
   red dwarf 0.432), our period and Gaia's parallax (1.449 mas), a 0.98 mas loop means the third star gives **4% of the
   light (2% to 7%)** (20,000 draws over the fit, parallax and mass errors; `scripts/s04_compare.py`, `data/results.json`).
   The model had assumed 3 to 8% for a K dwarf of that mass.

## What it means

- **The orbit is in the data, and our fit agrees with Gaia's and with the eclipse timing** on period, eccentricity and
  loop. It uses the same Gaia measurements as Gaia's own fit, so it is an independent fit, not independent data. The loop
  size fits an ordinary dim third star, but that rests on the model's masses.
- **The tilt pattern continues, more weakly.** For Carousel and Metronome the fitted tilt came out above the timing
  model's. Here it is again above (0.9 degrees past the top), but inside our own resampling range, so this star alone
  does not show a miss. Three in the same direction is a hunch to test, not a finding.
- **The error bars are probably too small.** Chi-square is twice what noise alone gives, so treat the ranges as lower
  limits. The conclusions here do not hang on them: the three numbers match Gaia's own orbit, which has similar errors.
- Following "when in doubt, downgrade", Jitter's tier and case page are unchanged and no case version is added: no
  headline number changed.

## Hunch (not a finding)

Across the three triples, the timing models' tilts come out a little low (Carousel 0.2 to 1.4 degrees, Metronome 2.4,
Jitter 0.9 above the model's top). Three of three in the same direction is still few; a test is the joint fit of
timings and positions with masses free, which is not done.

## Data and limits

- Sources: Gaia DR4 EpochAstrometryGoldenSample (ESA bulk Parquet files, read 5 Dec 2026 about 08:45 UTC); Gaia's orbit
  and the model values are from `cases/TTC-0004/` (`gaia_dr4/`, `orbit-model/data/forecast.json`, `best_fit_named.json`).
- The fit treats the star's light centre as moving on one orbit and does not use the eclipse timings; a joint fit with the
  timings (masses free) is not done (unmeasured, queued). Resampling errors cover the fit only, not any systematic error
  in Gaia's scan angles or times. The light-share number depends on the model's masses (the F star's mass error of 0.1 Suns
  is assumed) and uses Gaia's parallax error (0.0076 mas).

## Suggested test improvements

none
