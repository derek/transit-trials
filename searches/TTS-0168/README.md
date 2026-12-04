# Trinity (TIC 167304040): Gaia DR4's curved path fits its 16-year orbit, but only weakly

**Result: Gaia's new data (DR4, 2 December 2026) show Trinity's position curving across the sky, and the size and
direction of that curve match what the 15.9-year eclipse-timing orbit of its candidate third star predicts. It is a
weak test, though: 15% of decoy orbits with the timing phase made up (44 of 300; 95% range 11-19%) fit Gaia's numbers
just as well. The check is consistent with the third-star reading and does not prove it. Trinity's tier does not
change.**

Run 4 December 2026 (17:40 UTC) by Claude (model `claude-sonnet-5-5`) for the project, as the hourly run for ledger line
B20. It is a one-star follow-up, not a sample search: there is no detection cutoff, no upside-down light-curve run and no
planted fakes. The topic intro was drafted with Haiku (Platform credit); the Haiku draft of this README was unusable (it
gave the case a tier and invented "suggestions"), so this text is written by hand from `data/results.json`.

## What we looked for (topic intro)

- **What:** Trinity's two eclipsing stars (every 5.82 days) have eclipse times that swing by 26.5 minutes each way on a
  15.9-year cycle, as a hidden third star pulling the pair around would cause ([TTC-0005](../../cases/TTC-0005/)).
  Nobody has seen that third star directly.
- **Why:** if it is real, the pair's light should also wobble very slightly on the sky as the third star pulls. Gaia's
  DR4 lists Trinity with an "acceleration" solution (its path curves at 11 times its error). Whether that curve has the
  size and direction the timing orbit predicts is a check that does not depend on the timing data.
- **How:** the timing orbit fixes the orbit's shape and where the stars are in it today. Three things are not known:
  the orbit's tilt, which way it is turned on the sky (node angle), and how much of the system's light the third star
  adds. We fit those three to Gaia's four numbers (acceleration east and north, and how each is changing), and use
  300 decoy orbits with random timing phase as the control. One degree of freedom is left, so this is a consistency
  check with little spare power.

## What happened

1. **Gaia's numbers** (`../../cases/TTC-0005/gaia_dr4/t_nss_acceleration_astro.csv`, solution JerkColour, significance
   11.0, parallax 1.4726 mas): acceleration east -0.0875 +- 0.0084, north -0.0280 +- 0.0069 mas/yr^2; change of
   acceleration east -0.084 +- 0.016, north +0.002 +- 0.016 mas/yr^3. The total, 0.092 mas/yr^2, is 0.062 AU/yr^2 at
   Trinity's distance.
2. **Best fit** (`scripts/s01_fit.py`, `data/results.json`): orbit tilt 80 degrees, third star about 1.05 solar masses on
   a 9.1 AU relative orbit (the timing orbit gives at least about 1.0), and a light balance |k| of 0.117 (k is the third
   star's share of the system's mass minus its share of the light). Chi-square 5.94 for 1 degree of freedom.

   | | Predicted | Measured | Pull |
   |---|---|---|---|
   | acceleration east (mas/yr^2) | -0.092 | -0.087 +- 0.008 | 0.6 sigma |
   | acceleration north | -0.029 | -0.028 +- 0.007 | 0.1 sigma |
   | change of acceleration east (mas/yr^3) | -0.046 | -0.084 +- 0.016 | **2.3 sigma** |
   | change of acceleration north | -0.002 | +0.002 +- 0.016 | 0.3 sigma |

   The size and direction of the acceleration are right; the one miss is how fast the eastward acceleration changes
   (2.3 sigma). With one degree of freedom left, a chi-square of 5.94 has a chance of about 1.5% if the model were exactly right, so the fit is not clean; we did not find out whether the miss is the model or the Gaia solution.
3. **What the curve says about the third star's light.** The two signs of k (node angle 86 or 266 degrees) give identical
   sky motion, so Gaia cannot tell them apart. Positive k means the third star adds about 24% of the total light (31% of
   the pair's light); negative k means 47% of the total (90% of the pair's). The case page's two earlier estimates are 30%
   (eclipse shapes) and about 70% (47-94%, Gaia brightness): each branch lands near one of them. This does not decide
   between the two estimates.
4. **Uncertainty from the timing orbit** (100 trials varying period, amplitude, eccentricity within their errors and the
   pair's mass between 1.6 and 2.4 solar masses): chi-square 5.8-6.4 (5th to 95th percentile), |k| 0.091-0.145, tilt
   78-84 degrees, third star 0.96-1.19 solar masses; light share 0.21-0.26 of the total (positive branch) or 0.43-0.50
   (negative branch). The orbit's periastron time and orientation errors were not varied (unmeasured).
5. **Control: decoy timing orbits.** 300 orbits with the same period, shape and amplitude but a random periastron time and
   orientation, each fitted the same way on the same grid: 44 (15%, 95% range 11-19%) fit Gaia's four numbers as
   well as the real orbit (chi-square 6.14 or lower on the coarse grid used for decoys); 29 (10%, 7-14%) did so with a
   light balance inside the real orbit's range. The decoys' median chi-square is 19.2. So the real orbit fits better
   than most random ones, but about 1 in 7 random ones also fit.
6. **Not done.** Gaia DR4's individual position measurements (EPOCH_ASTROMETRY, 86 passes of 10 readings each, ESA
   DataLink, third try; saved as `data/dr4_epoch_astrometry_5280249737354083200.csv`) were downloaded but not fitted:
   their data model is at CCD level and was not worked out inside the time box. A direct fit would use far more than four
   numbers and is queued. The fit's decoy and error runs are in `data/decoy.json`, `data/mc.json`.

## What it means

- **Consistent, weak.** Gaia sees a curved path of the right size and direction for a ~1 solar-mass third star on the
  16-year timing orbit. A wrong-phase orbit would typically fail (median chi-square 19), but 15% fit, so this adds little
  on its own. Following "when in doubt, downgrade", Trinity's tier and case page are unchanged; the case's own caveat
  (the third star has not been seen) stands.
- **Hunch, not a finding:** the curve's size fits a third star of about one solar mass that adds either about a third or
  about nine-tenths as much light as the pair. A direct fit to DR4's individual positions, or a spectrum of the third
  star, would test it; the two light estimates already disagree by a factor of two, so one of them is probably off.
- Gaia DR4 forecast tally: the case's forecast said "Gaia should again list an acceleration or a long orbit" and could
  not say how large the loop would be. DR4 lists an acceleration (significance 11): **came true**, with the size now
  checked as above.

## Data and limits

- Sources: Gaia DR4 `nss_acceleration_astro` (ESA, saved in the case folder), ESA DataLink EPOCH_ASTROMETRY (2 Dec data
  release, fetched 4 Dec 2026 ~17:44 UTC), timing orbit from [TTS-0029](../TTS-0029/). No archive failed except that the
  DataLink server answered empty twice before the third try.
- The model assumes Gaia's acceleration and its change are the first and second terms of a polynomial in time about
  J2017.5 over 66 months, and that the photocentre follows a point-mass pair-and-third-star orbit. A real Gaia fit uses
  uneven scanning times; we fitted evenly spaced model points. The timing orbit's amplitude, period and eccentricity
  come from 48 timing points (TESS and ASAS).
- No tier cutoff, test or calibration file changed.

## Hunch

If the third star were as bright per unit of mass as the pair, the system's centre of light would barely move. Gaia sees a
clear curve, so the third star must be noticeably fainter (or brighter) than its mass alone says. A fit to DR4's
individual positions could say which, because it can use the sky direction, which the four numbers here cannot. Hunch,
not a finding.

## Suggested test improvements

none
