# Trinity (TIC 167304040): fitting the third star's orbit straight to Gaia's readings gives a light balance, but not its sign

**Result: fitting the eclipse-timing orbit of Trinity's candidate third star directly to Gaia DR4's 68 per-pass position
readings gives the same answer as the earlier fit to Gaia's summary numbers (TTS-0168): the orbit explains the readings far
better than a single star (chi-square 435 down to 336, with Gaia's excess noise left in), and the third star's light
balance comes out at |k| = 0.108 (resampling 95% range 0.042 to 0.167). It does not pick between the two possible
light shares (about 24% or 47% of the system's light, because the two read-outs differ only by turning the orbit 180
degrees on the sky), and the test is weak: 37 of 200 decoy orbits with a random timing phase (19%; 95% range 14-24%) fit
as well. Trinity's tier does not change.**

Run 8 December 2026 (7:40 PM Pacific; 03:40 UTC 9 Dec) by Claude (model `claude-sonnet-5-5`) for the project, as the
hourly run for queue file Q-0016 (hunch H-0168 asks for the same fit). DIPLO 0.17.0 (release commit bbeb77b, newest
official release, source PyPI). It is a one-star measurement, not a sample search: there is no detection cutoff, no
upside-down light-curve run and no planted fakes (a planted-signal check of the fit is in step 5). The topic intro and
this text were written by hand (no Platform-credit draft this run).

## What we looked for (topic intro)

- **What:** Trinity's two eclipsing stars (every 5.82 days) have eclipse times that swing on a 15.9-year cycle, as a
  hidden third star pulling the pair around would cause ([TTC-0005](../../cases/TTC-0005/)). Nobody has seen that third star.
- **Why:** if the third star adds light, the pair's centre of light moves less than the pair does. The size of that
  motion tells how much light the third star gives off, which the eclipse shapes (30%) and Gaia's brightness (47-94%)
  disagree on.
- **How:** Gaia DR4 lists every pass's raw position reading. We fix the orbit's shape and timing from the eclipse timing
  (TTS-0029) and fit the unknowns (tilt, node angle, light balance k) straight to those readings, with resampling errors,
  shuffled-data and random-phase decoys, and a planted-signal check.

## What happened

1. **Data and source.** Gaia DR4 epoch astrometry for Gaia DR3 5280249737354083200, 86 passes, read from the copy saved
   by TTS-0168 (`../TTS-0168/data/dr4_epoch_astrometry_5280249737354083200.csv`, the same Gaia DR4 table; no download
   this run). 68 passes had a reading Gaia used (2014.9 to 2020.1, 5.2 years: a third of the 15.9-year orbit).
   `scripts/s01_load.py` reduces them to one along-scan point per pass (recipe of `ops/gaia-dr4/scripts/bh_gb5.py`).
2. **Fit** (`scripts/s02_fit.py`, `data/fit_exs.json`, `data/fit_noexs.json`). Period, eccentricity, orientation and
   periastron time are fixed from the timing orbit; tilt and node angle are searched on a grid; the light balance k and
   the five ordinary star parameters (position, motion, parallax) are fitted straight to the readings.

   | (68 passes) | single star | timing orbit | acceleration only | free orbit shape, same period |
   |---|---|---|---|---|
   | chi-square, Gaia excess noise left in | 434.7 | **336.3** | 351.2 | 336.5 |
   | chi-square, CCD errors only | 857.4 | 660.5 | 686.8 | 662.3 |

   Best: tilt 81 degrees (77.5 in the coarse grid; 198 grid cells within 2 sigma, so the tilt is open), third star
   about 1.05 solar masses on a 9.1 AU relative orbit, |k| = 0.111 (0.104 with CCD errors only). Chi-square stays far
   above the 62 degrees of freedom either way, so the errors are underestimated by a factor of about 2.3 (as for Carousel,
   TTS-0181), and the resampling ranges below are the honest ones.
3. **Resampling** (`scripts/s03_controls.py`, `data/controls_exs.json`; 150 resamples of the passes, each refit from scratch
   on a coarser grid): |k| = 0.099 median, 95% range 0.042 to 0.167 (CCD errors only: 0.096, 0.041 to 0.161).
4. **Controls** (200 each). Shuffling single-star residuals among passes: the timing orbit never improves chi-square by
   as much as the real data (shuffled copies best 70 against real 98: 0 of 200). Random-phase decoy orbits: median
   improvement 89, and 37 of 200 reach the real 98 (19%; 95% range 14-24%; CCD errors only 33 of 200); 44 of 200 also reach
   |k| 0.108, 31 of 200 both (`data/controls_exs.json`). The real curvature is not noise, but the curvature alone cannot say that this
   particular timing phase is the right one: a 5-year piece of a 16-year orbit looks like a curved path, and nearly any
   phase can make one.
5. **Planted signal** (`scripts/s04_injection.py`, `data/injection.json`, 40 each, on Trinity's own scan times): planting k = 0.10
   (tilt 60, node 120) gives back |k| 0.090 (0.043 to 0.170); planting k = 0 gives 0.025 (0.005 to 0.060). The real 0.108
   is above what k = 0 gives back. The tilt is not recovered (20 to 90 degrees both times).
6. **The sign of k is not decided.** Turning the orbit by 180 degrees on the sky gives exactly -k with an identical
   chi-square (`data/fit_exs.json`, `branch_kpos`, `branch_kneg`), so the readings alone cannot say whether the third star
   gives about 24% of the system's light (k positive) or about 47% (k negative), assuming the pair weighs 1.9 solar masses.
   A fit that chose one would be new information; this one does not. A velocity curve of the pair would choose.

## Hunch follow-up

Tests H-0168 (raised in TTS-0168): "the third star must be noticeably fainter or brighter per unit of mass than the pair".
HELD UP IF the fitted light share differs from its mass-based expectation by more than the fit's resampling error.
**Verdict: inconclusive.** |k| = 0.108 is above 0 by more than the resampling error and above what a planted k = 0 gives back
(0.06), but 31 of 200 decoy orbits (16%; 95% range 11-21%) match both the fit improvement and |k|, and the sign is open,
so the fitted share cannot be compared with one number. When in doubt it is not "held up".

## What it means

- Gaia's raw readings agree with the earlier summary-number fit: same tilt region, same |k| (TTS-0168: 0.117). Reading
  them directly adds no new constraint on tilt or sign.
- The third star is probably not as bright as the mass would suggest for a star like the pair (|k| above 0), but this
  is a lead-sized hint, not a result. Trinity's tier and case page are unchanged (when in doubt, downgrade).
- More data (Gaia's later releases, a velocity curve of the pair) would settle it. DR4 covers only a third of the orbit.

## Data and limits

- Timing orbit from `searches/TTS-0029/data/tic167304040/summary.json` (via `searches/TTS-0168/scripts/s01_fit.py`); pair
  mass 1.9 solar masses (range 1.6 to 2.4 in the case file) was fixed, not varied. Source of the astrometry: Gaia DR4
  EpochAstrometry rows as saved by TTS-0168 (ESA archive). No archive was down.
- Not done: a joint fit with the eclipse timings, and a fit that varies the pair mass.
- Model and ranges come from `data/*.json`; scripts in `scripts/` (s01 load, s02 fit, s03 controls, s04 planted signal, s05 record).

## Hunch

Hunch: none this run.

## Suggested test improvements

none.
