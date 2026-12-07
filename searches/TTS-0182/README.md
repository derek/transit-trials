# Metronome (HD 34001, TIC 55369219): our own fit to Gaia DR4's star positions matches the 622-day third-star orbit and says the third star gives about 13% of the light

**Result: fitting an orbit ourselves to Gaia DR4's individual position measurements of Metronome gives a 621.2-day
orbit (95% range 619.4 to 623.2) with an eccentricity of 0.27 and a loop of 1.22 milliarcseconds. That matches the
eclipse-timing orbit (622.9 days, 0.28) and Gaia's own published orbit (621.8 days, 1.204 milliarcseconds). The loop
size, together with the three-star model's masses, says the third star gives roughly 13% of the system's light (11% to
14%). The tilt misses the three-star model's outer-orbit tilt by 2.4 degrees. Metronome's tier does not change.**

Run 5 December 2026 (07:45 UTC) by Claude (model `claude-sonnet-5-5`) for the project, as the hourly run for ledger line
B21. It is a one-star follow-up, not a sample search: there is no detection cutoff, no upside-down light-curve run and no
planted fakes. The topic intro and this text were written by hand (no Platform-credit draft this run). It reuses the
method and scripts of [TTS-0181](../TTS-0181/) (Carousel).

## What we looked for (topic intro)

- **What:** Metronome ([TTC-0002](../../cases/TTC-0002/)) is a bright pair of stars that eclipse each other every 3.96 days.
  Their eclipses arrive up to six minutes early and late on a 623-day cycle, which we read as a third star of about one Sun
  pulling the pair around. Gaia DR4 (2 December 2026) published its own orbit for the star.
- **Why:** Gaia's orbit is one team's fit. Fitting the raw positions ourselves, from scratch and without looking at
  Gaia's answer, shows whether the orbit is really in the data. The size of the loop also tells us something the eclipses
  could not: how much light the third star gives, which our model had left open.
- **How:** Gaia measured the star's position along its scan direction on 85 passes, 2014-2020. We combine each pass's
  readings (71 passes had usable ones), fit a moving, orbiting star with the period free, and test the result by
  resampling the passes (150 times), by shuffling the leftover scatter among passes (100 copies, the control) and by
  leaving each year out in turn.

## What happened

1. **Data and source.** The Gaia DR4 table was read from ESA's bulk files
   (`cdn.gea.esac.esa.int/Gaia/gdr4/Golden_sample/EpochAstrometryGoldenSample`, region 8100, file `_004`, same data
   release; ESA's DataLink service was not tried because it gave no reply to the previous run). 85 passes; 14 had no
   reading Gaia used, leaving 71 (2014.9 to 2020.0, about three orbits).
   `data/dr4_epoch_astrometry_4760746504864058112.parquet` holds the rows.
2. **Orbit fitted from scratch** (`scripts/s02_fit.py`, the fitter in `ops/gaia-dr4/scripts/bh_gb5.py`; period and
   eccentricity free, never started from Gaia's answer). Weights use each reading's own error; Gaia's per-pass
   "excess noise" (0.60 mas) was left out, as for Carousel; with it the answers barely move (below).

   | | Our fit (95% range from resampling) | Three-star timing model | Gaia's own orbit |
   |---|---|---|---|
   | period | 621.2 d (619.4 to 623.2) | 622.86 +- 0.23 d | 621.84 +- 1.2 d |
   | eccentricity | 0.274 (0.237 to 0.305) | 0.283 | 0.272 +- 0.019 |
   | loop (half long axis) | 1.221 mas (1.209 to 1.237) | 1.2 to 2.2 (most likely 1.6) | 1.204 +- 0.011 |
   | tilt | 81.90 deg (81.08 to 82.92) | 79.47 +- 0.28 (outer orbit) | 82.17 +- 0.49 |

   Chi-square 59 for 59 degrees of freedom. With Gaia's excess noise left in: period 621.4 d, loop 1.222 mas, tilt
   81.97 deg (`data/fit_with_excess_noise.json`, `data/boot_with_excess_noise.json`).
3. **Is it really an orbit?** Yes: the orbit lowers chi-square from 22,173 to 59, and the best of 100 shuffled copies
   improves by 9,043 against 22,114 for the real data (`data/boot_ccd_errors_only.json`).
4. **Period tied to the timing value.** Fixing the period at 622.8 days gives loop 1.224 mas, tilt 81.98 deg, chi-square
   63.2 against 59.2 free (`data/fit_ccd_errors_only.json`, `fixedP`); 627.8 days is clearly worse (125).
5. **Leave one year out** (7 fits): period 620.7 to 622.2 d, loop 1.216 to 1.226 mas, tilt 81.63 to 82.24 deg; no single
   year drives anything.
6. **How much light does the third star give?** The photocentre loop equals the orbit's size times (third star's mass share
   minus its light share). With the three-star model's masses (third star 1.05 Suns, pair 2.55 Suns), our period and
   Gaia's parallax (3.41 mas), a 1.22 mas loop means the third star gives **12.7% of the light (11.1% to 14.4%)**
   (20,000 draws over the fit, parallax and mass errors; `scripts/s04_compare.py`, `data/results.json`). An ordinary
   1.05-Sun star would give about 15%.

## What it means

- **The orbit is in the data, and our fit agrees with Gaia's and with the eclipse timing** on period and eccentricity. It
  uses the same Gaia measurements as Gaia's own fit, so it is an independent fit, not independent data.
- **The third star may be an ordinary star after all.** The case page's open question was that the third star looked
  dimmer than a star of its mass should. The loop size points to about 13%, close to the ordinary 15%. This rests on
  the model's masses and on the loop being all orbit, and two other readings still disagree: the eclipse shapes prefer
  almost no third light and the system's total brightness suggests 19 to 37%. So it narrows the question; it does not close it.
- **The tilt is 2.4 degrees above the timing model's outer-orbit tilt** (79.47 +- 0.28, which relies on the third star's
  small pull on the pair), outside our resampling range. Our tilt equals the eclipsing pair's own 81.59 degrees, so the
  Gaia positions are consistent with the two orbits lying in nearly the same plane; the model's 2.1 degree offset between
  them is not supported by positions alone. Why is not known.
- Following "when in doubt, downgrade", Metronome's tier and case page are unchanged and no case version is added: no
  headline number changed.

## Hunch (not a finding)

Both Metronome and Carousel (TTS-0181) show the same pattern: Gaia's positions agree with our timing orbits on period and
size, and the one number that misses is the tilt (here 2.4 degrees, there 0.2 to 1.4). Two out of two is too few to say
the timing models' tilts are biased; a test would be Jitter (the third of the three triples with a Gaia orbit).

## Data and limits

- Sources: Gaia DR4 EpochAstrometryGoldenSample (ESA bulk Parquet files, read 5 Dec 2026 about 07:50 UTC); Gaia's orbit and
  the model values are from `cases/TTC-0002/` (`gaia_dr4/`, `orbit-model/data/headline.json`).
- The fit treats the star's light centre as moving on one orbit and does not use the eclipse timings; a joint fit with the
  timings (masses free) is not done. Resampling errors cover the fit only, not any systematic error in Gaia's scan angles
  or times. The light-share number depends on the model's masses and uses Gaia's parallax error (0.0071 mas).

## Suggested test improvements

none
