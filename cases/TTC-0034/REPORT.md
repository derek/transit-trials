# TTC-0034 Huddle: NLTT 51361 (TIC 427240420)

**Result (Vetted): Vetted known triple (Irwin et al. 2018). Our new part is the third star's 322-day orbit from eclipse timing, which passed every test we can run and also matches the third star's 2013-2016 speeds from Irwin's spectra.**

NLTT 51361 (LP 107-25) is a fast-moving trio of small red stars about 156 light-years away. Two
of them, of about 0.43 and 0.15 Suns, eclipse each other every 1.39 days. In 2018 Irwin and
colleagues found the lines of all three stars in its spectrum and called the third a distant
companion. This is their find, not ours.

What our search adds is the third star's orbit. From 2019 to 2024 the eclipses arrive up to 1.7
minutes early and late on a 322-day cycle (0.88 years), slightly oval. So the third star is not
far away at all: it circles the pair at roughly the Earth's distance from the Sun. A check with
older data backs this up. The third star's own speeds that Irwin's team measured in 2013 and 2016
fall on the curve our orbit predicts, years before TESS saw the eclipses. Both fits say the third
star weighs about a fifth of the Sun.

A correction: the search page first gave this orbit as 230 days. A wider re-scan of trial periods
found 322 days, which fits the eclipse times 7 times better (see the caveats).

## Found by others

- [Irwin et al. 2018, AJ 156, 140](https://ui.adsabs.harvard.edu/abs/2018AJ....156..140I/abstract): LP 107-25 is a 1.388-day eclipsing pair of red dwarfs (0.43 and 0.15 Suns) in a triple-lined system, with substantial light from a third star they describe as a distant companion; no orbit is given for the third star.

## What was measured (29 Nov 2026, search [TTS-0074](../../searches/TTS-0074/README.md))

| | |
|---|---|
| Eclipses | every 1.3884 days (16.4% and 6.9% deep) |
| Timing swing | ±1.69 ± 0.04 minutes (light travel across the third star's orbit) |
| Third star's orbit | 322 ± 1 days (0.88 years), eccentricity 0.33 ± 0.03 (fit to 335 eclipse times in 10 TESS sectors, 2019-2024) |
| Third star's mass | at least 0.19 Suns; 0.14 to 0.29 from the third star's own speeds (pair of 0.43 + 0.15 Suns, weighed by Irwin et al. 2018) |
| Forecast loop in Gaia DR4 | 1.7 to 3.6 milliarcseconds (half the long axis of the light centre's loop; forecast P1) |
| Distance | about 156 light-years (Gaia parallax 20.85 mas) |

![Eclipse timing](figures/timing_427240420.png)

## Tests
- **null_run** (pass): Timing score 5,791 (deeper eclipses) against a sample cutoff of 410, the 95th percentile of fake eclipses copied into 2,295 stars' own data.
- **noise_ceiling** (pass): The wobble is 3.0 minutes peak to peak; the largest of 12 fakes in the star's own data reached 0.14. 22 times larger (rule: 5 times).
- **wobble_recovery** (pass): The same wobble planted in the star's own data came back with the right size and period at full, half and quarter size: 9 of 9 tries.
- **pri_sec** (pass): Deeper and shallower eclipses move together (swings 1.40 and 1.30 minutes, half-difference 0.09), as a third star causes.
- **odd_even** (pass): Odd and even eclipses are equally deep (16.4% and 16.3%, 0.8 sigma apart), and a shallower eclipse (6.9%) sits at half phase, so the 1.388-day period is not doubled.
- **pixels** (pass): The target is the best host in all 10 sectors; ten other Gaia stars within 100 arcseconds are bright enough in principle and all fit far worse. A free fit puts the lost light 5.0 ± 0.4 arcseconds from the catalogue position, a quarter of a TESS pixel, for a star that moves 0.19 arcseconds a year.
- **holdout** (pass): Fitted from scratch on the eclipses before 15 March 2024 only (234 of 335), the orbit (324 days) predicted the 101 later eclipses to 0.22 minutes (rms of 2 sector averages); a fixed schedule missed by 1.24 minutes. Rule set before the run: under half the fixed schedule's error. (source: ../../searches/TTS-0074/data/holdout.json)
- **independent** (Third star's own speeds, pass): The third star's speeds from Irwin et al. 2018 (six nights in 2013 and one in 2016) follow the curve our TESS orbit predicts, with only its zero point and scale fitted: chi-square 0.4 for 5 degrees of freedom, against 33 for a constant speed. The scale gives a third star of 0.19 Suns (0.14 to 0.29), just above the timing's minimum, so the outer orbit is seen nearly edge-on. Six of the seven speeds come from one 18-day run, so this is mainly a check of the 2013 slope and the 2016 value. (source: ../../searches/TTS-0074/data/rv_check.json)
- **luminosity** (Third star's light, pass): The system is about 0.3 magnitudes brighter than two red dwarfs of its colour should be (chi-square 5.9 without a third star, 0.24 with one), as a third star would make it; Irwin et al. measured the third star's share as 16 ± 5% of the light. (source: ../../searches/TTS-0074/data/light_check.json)
- **physics** (Third-star orbit, pass): A light-travel orbit of 322 days fits all 335 eclipse times to within their errors plus a little extra scatter (scaled chi-square 1.5); a fixed schedule fits about 11,600 chi-square units worse. (source: ../../searches/TTS-0074/data/final_fit.json)
- **gaia_rv_scatter** (info): Gaia DR3 measured the star's speed swinging by 102 km/s (robust amplitude); Irwin's pair masses predict about 83 km/s from end to end for the brighter star, so the two agree roughly.
- **known** (info): Known triple: Irwin et al. 2018 (all three stars' lines in its spectrum; no orbit for the third star). We found no published orbit for the third star. Scripted look-up of ADS, SIMBAD, VizieR and VSX, 29 Nov 2026.

## Caveats
- The search page (TTS-0074) first gave this orbit as 230 days, eccentricity 0.77. The sweep's fit tried 30 trial periods and stopped in the wrong valley. A re-scan of 160 trial periods, run because this star's two answers disagreed (230 days against the 322-day sine wave of the timing step), finds 322 days with a 7 times smaller scaled chi-square (1.5 against 11.7). The 322-day orbit is also the one that matches the third star's 2013-2016 speeds, which played no part in choosing it (docs/MOTIVATED_BY.md).
- Irwin et al. called the third star distant; our orbit puts it at roughly 1 AU from the pair. Their speeds, which change by 6.6 km/s in 18 days, agree with a close orbit.

## Written predictions for Gaia DR4 (made 29 Nov 2026, before the 2 Dec release)
- **P1** (2 Dec 2026, Gaia DR4): Gaia DR4 finds the star's light centre moving on an orbit of 318 to 326 days (most likely 322) with eccentricity 0.25 to 0.41, a loop 1.7 to 3.6 milliarcseconds in size (half the long axis), with the third star passing closest to the pair between 25 November and 25 December 2017 (and every 322 days before and after). *How checked:* Gaia DR4's orbit solution for this star (DR4 covers July 2014 to January 2020, about 6 turns of this orbit). A clearly different period, eccentricity or closest-pass date counts against the model; a period near 230 days would favour the search page's first, wrong answer.

## Records
- Verdicts table run `2026-11-29_ttc-0032-0034-cases_7c3c58` (see `searches/TTS-0074/scripts/record_case_verdicts.py`).
- Numbers: `searches/TTS-0074/data/final_fit.json`, `holdout.json`, `light_check.json`, `dr4_forecast.json`, `period_scan.json`, `rv_check.json`. Scripts: `searches/TTS-0074/scripts/` (`period_scan.py`, `final_fit.py`, `holdout.py`, `light_check.py`, `dr4_forecast.py`, `case_figs.py`, `rv_check.py`).
- Literature look-up: `literature/literature_lookup.json`.
- Nothing has been sent outside the project.
