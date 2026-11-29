# TTC-0033 Glare: HD 22220 (TIC 418292424)

**Result (Vetted): Vetted known triple (Oblak et al. 2007). Our new part is the third star's 3.7-year orbit from eclipse timing, which passed every test we can run, including a hold-out prediction and the pixel test.**

HD 22220 (CU Cam) is a bright white star, about 600 light-years away, that is really two stars
eclipsing each other every 3.36 days: a hot star about twice the Sun's mass and a smaller,
fainter companion. In 2007 Oblak and colleagues found the lines of a third star in its spectrum,
with speeds that change over a long period. Hipparcos and Gaia also see its path across the sky
curving. This is their find, not ours.

What our search adds is the third star's orbit, which we could not find published anywhere.
From 2019 to 2024 the eclipses arrive up to 7.7 minutes early and late: the pair is carried nearer
to us and farther away on a 3.7-year (1,348-day), clearly oval orbit. The third star should weigh
about a Sun or a little more and give only about 5 to 15% of the light, so it hides in the
glare of the bright star. Gaia DR4 (2 Dec 2026) should show the orbit; our forecasts are below.

## Found by others

- [Oblak, Kurpinska-Winiarska & Carquillat 2007, IAU Symposium 240, 125](https://ui.adsabs.harvard.edu/abs/2007IAUS..240..125O/abstract): Reports CU Cam as a spectroscopic triple whose third star's speed changes over a long period, together with changes in the eclipsing pair's centre-of-mass speed (from the abstract; no period is given there).

## What was measured (29 Nov 2026, search [TTS-0074](../../searches/TTS-0074/README.md))

| | |
|---|---|
| Eclipses | every 3.3638 days (16.9% and 3.1% deep: a bright star and a much fainter one) |
| Timing swing | ±7.67 ± 0.07 minutes (light travel across the third star's orbit) |
| Third star's orbit | 1,348 days (3.7 years; 1,344 to 1,356), eccentricity 0.52 ± 0.01 (fit to 117 eclipse times in 9 TESS sectors, 2019-2024) |
| Third star's minimum mass | about 0.96 Suns (for a pair of about 3.0 Suns (about 2.0 + 0.9, estimated from brightness, colour and eclipse depths, not weighed)) |
| Forecast loop in Gaia DR4 | 2.8 to 4.4 milliarcseconds (half the long axis of the light centre's loop; forecast P1) |
| Distance | about 602 light-years (Gaia parallax 5.42 mas) |

![Eclipse timing](figures/timing_418292424.png)

## Tests
- **null_run** (pass): Timing score 69,886 (deeper eclipses) against a sample cutoff of 410, the 95th percentile of fake eclipses copied into 2,295 stars' own data.
- **noise_ceiling** (pass): The wobble is 15.1 minutes peak to peak; the largest of 12 fakes in the star's own data reached 0.37. 41 times larger (rule: 5 times).
- **wobble_recovery** (pass): The same wobble planted in the star's own data came back with the right size and period at full, half and quarter size: 9 of 9 tries.
- **pri_sec** (pass): Deeper and shallower eclipses move together (swings 7.4 and 7.9 minutes, half-difference 0.23), as a third star causes; a turning orbit would move them in opposite directions.
- **odd_even** (pass): Odd and even eclipses are equally deep (16.88% and 16.87%, 0.1 sigma apart), and a much shallower eclipse (3.1%) sits at half phase, so the 3.364-day period is not doubled.
- **pixels** (pass): On target in all 9 sectors of TESS images: the lost light sits 0.48 ± 0.27 arcseconds from the star; the nearest other candidate source fits far worse.
- **faint_neighbour** (pass): No other Gaia star within 100 arcseconds is bright enough to fake eclipses this deep.
- **holdout** (pass): Fitted from scratch on the eclipses before 17 December 2022 only (82 of 117), the orbit (1,421 days, 5% longer than the full fit) predicted the 35 later eclipses to 2.6 minutes (rms of 4 sector averages); a fixed schedule missed by 17.3 minutes. Rule set before the run: under half the fixed schedule's error. (source: ../../searches/TTS-0074/data/holdout.json)
- **independent** (Earlier signs of a companion, pass): Oblak et al. 2007 saw a third star's lines with changing speeds; Hipparcos alone saw the path curve (Makarov & Kaplan 2005), and Hipparcos and Gaia together disagree on its motion (Brandt 2021, chi-square 317; Kervella et al. 2022, signal-to-noise 17). Gaia DR3's single-star fit is poor (RUWE 3.7).
- **gaia_rv_scatter** (info): Gaia DR3 measured the star's speed swinging by 114 km/s (robust amplitude); a pair of about 2.0 and 0.9 Suns on a 3.36-day orbit should swing the bright star by about 127 km/s from end to end, so the two agree roughly.
- **luminosity** (Third star's light, pass): A third star of 0.9 to 1.3 Suns gives only 4 to 14% of the red light beside a hot star of about 2 Suns. The system's brightness and colours fit with it (chi-square 3.3) as well as without it (2.0), so it can hide in the glare. (source: ../../searches/TTS-0074/data/light_check.json)
- **physics** (Third-star orbit, pass): A light-travel orbit of 1,348 days fits all 117 eclipse times to within their errors plus extra scatter (scaled chi-square 15, mostly from a few shallow-eclipse times in early 2024); a fixed schedule fits about 190,000 chi-square units worse. (source: ../../searches/TTS-0074/data/final_fit.json)
- **known** (info): Known triple: Oblak et al. 2007 (third star from spectra). We found no published period for the third star's orbit. Our scripted look-up missed that paper at first because it searched ADS for "V* CU Cam" exactly as SIMBAD writes it; searching "CU Cam" finds it.

## Caveats
- We read only the abstract of Oblak et al. 2007; the full paper might give a period for the third star. If so, our orbit is a check of theirs, not a first.
- Nobody has weighed the pair in a paper we could find. The minimum third-star mass (about 0.96 Suns) uses masses estimated from brightness, colour and eclipse depths. No archive spectra to weigh it with: the star is too far north for GALAH, RAVE and TESS-HERMES, and Gaia DR3 has no two-body orbit for it.
- The star may also pulsate (a 2025 TESS study lists it as a candidate slow, g-mode pulsator), which could add some of the extra timing scatter.

## Written predictions for Gaia DR4 (made 29 Nov 2026, before the 2 Dec release)
- **P1** (2 Dec 2026, Gaia DR4): Gaia DR4 finds the star's light centre moving on an orbit of 1,335 to 1,365 days (most likely 1,348) with eccentricity 0.48 to 0.56, a loop 2.8 to 4.4 milliarcseconds in size (half the long axis), with the third star passing closest to the pair between 20 July and 20 August 2018 (and between 5 November and 15 December 2014). *How checked:* Gaia DR4's orbit solution for this star (DR4 covers July 2014 to January 2020, about 1.5 turns of this orbit). A clearly different period, eccentricity or closest-pass date counts against the model. A loop near 5 to 9 milliarcseconds would mean a dark third star.

## Records
- Verdicts table run `2026-11-29_ttc-0032-0034-cases_7c3c58` (see `searches/TTS-0074/scripts/record_case_verdicts.py`).
- Numbers: `searches/TTS-0074/data/final_fit.json`, `holdout.json`, `light_check.json`, `dr4_forecast.json`, `period_scan.json`. Scripts: `searches/TTS-0074/scripts/` (`period_scan.py`, `final_fit.py`, `holdout.py`, `light_check.py`, `dr4_forecast.py`, `case_figs.py`).
- Literature look-up: `literature/literature_lookup.json`.
- Nothing has been sent outside the project.
