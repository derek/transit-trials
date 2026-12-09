# TTS-0288: Q-0125, TIC 446886280's 0.611-day dip, pixel test and LEO-Vetter

**Result: ruled out. The idea (a faint dip that survived the cheap tests) did not survive the deep tests: the prediction was met.** DIPLO's
pixel test puts the dip on a faint neighbour, not on the star; the star-density test and LEO-Vetter also fail it. TIC 446886280 stays an
**unconfirmed signal at best and is no candidate**. No message to Derek is needed.

## Idea and prediction (written before the run)
Idea: TTS-0276 found a 0.6113-day, 619 ppm dip on TIC 446886280 (a 1.45-solar-radius star) that passed every cheap test. NASA's pipeline logged
a 0.6105-day signal here, never as a candidate. Prediction: it fails the pixel test or LEO-Vetter, because a 5-Earth-radius body at 0.6 days
round a big star is rare. Unmeasured if either test could not run.

## What was done
Ran `deep_periodic` (DIPLO 0.17.2, newest official release, commit a58856ff; `deep_tests_v16`, TRICERATOPS off per runbook rule 5) on the
real-sky vetting record from `searches/TTS-0276/data/search_*.jsonl.gz` (`scripts/s1_deep.py`, output `data/deep_446886280.json`).
Data: DIPLO's own light curve and Gaia look-ups answered; no copy had to be swapped. The Kepler/K2 look-up failed (information only, unmeasured).
- **Pixel host test: fail.** Over 9 sectors the dip fits best a faint star (Gaia DR3 5823315087406743552, G 19.1) 56.8" away, not the target
  (chi-squared better by 19,304). Caveat: that is a strange host for a 619 ppm dip (a 19th-magnitude star cannot do that on its own), so the
  fit is probably chasing noise or a shared-pixel systematic. Either way it does not put the dip on the target, and 35 catalogued stars were
  not excluded.
- **Star-density test: fail.** The dip's shape reads a star 0.13 times as dense as the measured one (fit rho 0.06 vs star 0.45 solar; 5.2 sigma).
- **LEO-Vetter: fail** (false-alarm flag; MES 22.9, 113 transits, odd/even and secondary fine).
- Not measured (so no pass): shape test (cannot tell), own-photometry aperture check (dip only 1.5x the scatter, needs 5, so the
  depth ratio to a 1-pixel aperture is unmeasured), split-half holdout (weaker half S/N 1.9).
- Not flagged: Gaia RUWE 0.82, no Gaia binary orbit, no Gaia eclipsing-binary entry at this star, no TESS-SPOC full-frame report (MAST, fetched 2026-12-09T17:00Z).
- **TRICERATOPS: not run and moot**, the signal is already ruled out (rule 5 would have skipped it anyway).

## Hunch
Hunch: none this run.

## Suggested test improvements
None.
