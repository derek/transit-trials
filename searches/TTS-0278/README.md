# TIC 420114772: the 0.2416-day wave is the star's own pulsation, not a second eclipsing pair

**Result: explained. The 0.24159-day signal that NASA's pipeline logged 26 times on this star is exactly 5 times the
period of the star's strongest pulsation (0.04832 d), and there is no brightness change of its own at 0.2416 d (power
0.00012, against 0.217 at the pulsation). No second eclipsing pair is needed. Nothing here is a candidate, no case is opened,
and no test changed.**

Run 9 December 2026 (about 2:40 AM Pacific) by Claude (model `claude-sonnet-5-5`) as the hourly run for queue file Q-0026.
DIPLO 0.17.2 (newest official release, source PyPI, release commit a58856f; same as the pin), used for its light-curve
loader only. Text written by hand (no Platform-credit draft). Script: `scripts/analyse.py`; numbers: `data/analysis.json`,
`data/tic_info.json`.

## What we looked for (topic intro)
- **What:** TIC 420114772 is a known eclipsing pair (3.235 d) with a hot (about 7,000 K) pulsating star. Is the extra 0.24159 d wave a second hidden eclipsing pair, or the pulsation?
- **Why:** a second pair would make it a triple or quadruple star; and the wave set the cutoff in two earlier searches (TTS-0086, TTS-0120).
- **How:** mask the 3.235 d eclipses, take the frequency spectrum of NASA's 2-minute light curve (42 sectors), fold at the wave's period, check it sector by sector, and check the neighbour star that TTS-0120 listed.

## Prediction and result
Prediction (posted at the start): a smooth wave means pulsation; sharp alternating dips would mean a second pair; unreadable data is unmeasured.
**Met: smooth wave, pulsation.**

## What was found
- Spectrum of the light curve with the eclipses masked (174,145 points, `data/analysis.json`): the strongest peak is 20.696 cycles per day (period 0.04832 d, power 0.217), then 40.49 and 37.71 per day (the second and third are independent pulsation modes, since 40.49 is not exactly twice 20.70). This matches Fetherolf et al. 2023's 0.0483 d wave found in TTS-0086.
- 0.24159 d is 5.00000 times 0.04832 d (ratio 4.99999). The spectrum has no peak of its own there (power 0.00012, the average is 0.0000034). A search for repeating dips at 0.2416 d is simply locking onto every fifth pulsation cycle.
- Folded at 0.04832 d the signal is a smooth sine of about 500 ppm (0.05%), not a sharp dip. Folded at 0.24159 d it is five smooth humps, with no alternation of deep and shallow dips as two eclipses would give.
- The pulsation peak is present in all 29 sectors with 1,000 or more good points (power 0.20-0.33 each time), so it is not a one-sector artefact.
- **Typo check:** TIC 420114776 is a different star, not a typo. It is a Tmag 13.3 star 20 arcseconds away (about one TESS pixel), 3.3 magnitudes fainter than TIC 420114772 (`data/tic_info.json`). The same wave on it in TTS-0120 is most likely light from the bright pulsator leaking into the faint star's pixels; this run did not test that, so it is a likely explanation, not a measured one.
- Already known as a pulsator: Fetherolf et al. 2023 (0.0483 d wave) and Dholakia et al. 2025 (pulsators whose beat drifts because of a companion), both found in TTS-0086's literature look-up. Not looked up again this run.

Not measured: the pixel test (whether the pulsation comes from the bright target rather than a neighbour). The wave is at 7,000 K-star pulsation frequencies and the target is 3 magnitudes brighter than its neighbour, so it is very likely the target, but that is not measured here.

## Hunch
Hunch: none this run. (A related note: a pulsating star's period times 5 shows up as a repeating-dip "signal"; TTS-0086/0120 already logged the pulsator problem in finding F-0006.)

## Suggested test improvements
None new. The weakness (a strong pulsator sets the upside-down cutoff) is finding F-0006; this run adds the cause: the 0.24159 d period is exactly 5 times the pulsation period, so a harmonic-of-pulsation check is what would catch it. One star, so a hunch about a fix, no cost measured.
