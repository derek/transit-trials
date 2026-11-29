# TTC-0032 Chorus: TIC 470124714

**Result (Vetted): Vetted. Every test we can run passed: the 2.1-year timing orbit is far above the noise in the star's own data, both kinds of eclipse move together, a fit to the first 70% of the eclipses predicted the rest, Gaia DR3 sees a curving path, and the pixel test puts the eclipses on this star. Nobody has weighed the stars.**

Two stars much like the Sun, about 460 light-years away near the north celestial pole, orbit each
other every 5.52 days and take turns passing in front of each other: the star dims by about 13% at
one eclipse and 12% at the other.

From 2019 to 2024 the eclipses arrive up to about 7 minutes early, then 7 minutes late, on a cycle
of 764 days (2.1 years). Both kinds of eclipse move together. That is what happens when a third star
circles the pair and carries it nearer to us and farther away: the light has a different distance
to travel. Gaia also sees the system's path across the sky curving, a separate sign of a companion.

The third star should weigh at least about as much as the Sun, so it is probably as bright as each
star of the eclipsing pair. The system's brightness and colour fit that, but also fit two slightly
heavier stars on their own, so the light can't settle it. We found no earlier study of this star as
a triple. Gaia DR4 (2 Dec 2026) should show the orbit; our forecasts are written below.

## What was measured (29 Nov 2026, search [TTS-0074](../../searches/TTS-0074/README.md))

| | |
|---|---|
| Eclipses | every 5.5194 days (about 13% and 12% deep; the second eclipse at phase 0.46, so the pair's orbit is slightly oval) |
| Timing swing | ±6.9 ± 0.8 minutes (light travel across the third star's orbit) |
| Third star's orbit | 764 days (2.1 years; 759 to 771), eccentricity 0.18 ± 0.12 (fit to 101 eclipse times in 13 TESS sectors, 2019-2024) |
| Third star's minimum mass | about 1.0 Suns (for a pair of about 1.8 Suns (estimated from brightness and colour, not weighed); 1.0 to 1.25 Suns over the pairs that fit) |
| Forecast loop in Gaia DR4 | 2.2 to 7.2 milliarcseconds (most likely about 4) (half the long axis of the light centre's loop; forecast P1) |
| Distance | about 464 light-years (Gaia parallax 7.02 mas) |

![Eclipse timing](figures/timing_470124714.png)

## Tests
- **null_run** (pass): Timing score 10,847 (deeper eclipses) against a sample cutoff of 410, the 95th percentile of fake eclipses copied into 2,295 stars' own data.
- **noise_ceiling** (pass): The wobble is 14.1 minutes peak to peak; the largest of 12 fakes in the star's own data reached 0.14. 101 times larger (rule: 5 times).
- **wobble_recovery** (pass): The same wobble planted in the star's own data came back with the right size and period at full, half and quarter size: 9 of 9 tries.
- **pri_sec** (pass): Deeper and shallower eclipses move together (swings 6.2 and 5.9 minutes, half-difference 0.65), as a third star causes; a turning orbit would move them in opposite directions.
- **odd_even** (pass): Odd and even eclipses are equally deep (12.9% and 13.1%, 0.3 sigma apart), and a different, slightly shallower eclipse sits between them, so the 5.519-day period is not doubled.
- **pixels** (pass): On target in all 13 sectors of TESS images: the lost light sits 0.39 ± 0.12 arcseconds from the star; the nearest other candidate source, 9.8 arcseconds away, fits far worse.
- **faint_neighbour** (pass): No other Gaia star within 100 arcseconds is bright enough to fake eclipses this deep.
- **independent** (Gaia's curved path, pass): Gaia DR3 fits an accelerating path across the sky (Acceleration7 solution, RUWE 3.1): a separate sign of a companion. Gaia gives no orbit.
- **holdout** (pass): Fitted from scratch on the eclipses before January 2023 only (70 of 101), the orbit (779 days) predicted the 31 later eclipses to 0.43 minutes (rms of 4 sector averages); a fixed schedule missed by 7.8 minutes. Rule set before the run: under half the fixed schedule's error. (source: ../../searches/TTS-0074/data/holdout.json)
- **physics** (Third-star orbit, caveat): The 764-day orbit follows every sector's average, but single eclipse times scatter about 0.5 minutes around it, 10 times their stated errors (scaled chi-square 157). Starspots are the likely cause: the star is listed as a spotted, rotating variable (VSX: EA+ROT). The scatter is folded into the error ranges. (source: ../../searches/TTS-0074/data/final_fit.json)
- **luminosity** (Third star's light, info): A third star of at least 1.0 Suns would give about 40 to 75% of the light. The system's brightness and colours (Gaia G, BP-RP, 2MASS Ks) fit three such stars (chi-square 0.02) but also two stars of about 1.05 Suns alone (0.3), so the light neither needs nor rules out the third star. (source: ../../searches/TTS-0074/data/light_check.json)
- **known** (pass): No third star or timing study found: scripted look-up of ADS, SIMBAD, VizieR and VSX (29 Nov 2026), plus ADS full-text searches for its catalogue names and its VSX name PMAK V70. It is listed in TESS eclipsing-binary and variable-star catalogues only.

## Caveats
- Nobody has weighed the pair. The minimum third-star mass (about 1.0 Suns) assumes a pair of about 1.8 Suns, estimated from Gaia's brightness and colour for main-sequence stars. No archive spectra to weigh it with: the star is too far north for GALAH, RAVE and TESS-HERMES, and Gaia DR3 has no two-body orbit for it.
- A third star of a Sun or more would add a lot of light, which would make the eclipses look shallower than they really are. A fit of the eclipse shape could measure that extra light; not done yet.
- The pair's orbit is slightly oval (second eclipse at phase 0.46), so its orbit may also turn slowly. That moves the two eclipses in opposite directions; here they move together, so it is not the main effect.

## Written predictions for Gaia DR4 (made 29 Nov 2026, before the 2 Dec release)
- **P1** (2 Dec 2026, Gaia DR4): Gaia DR4 finds the star's light centre moving on an orbit of 745 to 785 days (most likely 764) with eccentricity below 0.5, a loop 2.2 to 7.2 milliarcseconds in size (half the long axis; most likely about 4). *How checked:* Gaia DR4's orbit solution for this star (DR4 covers July 2014 to January 2020, about 2.6 turns of this orbit). A clearly different period, or a single-star fit with a low RUWE, counts against the model. A loop near 6 to 10 milliarcseconds would mean a dark third star (a white dwarf, say); a loop under 1 milliarcsecond with the right period would mean the third star is nearly as bright as the pair.

## Records
- Verdicts table run `2026-11-29_ttc-0032-0034-cases_7c3c58` (see `searches/TTS-0074/scripts/record_case_verdicts.py`).
- Numbers: `searches/TTS-0074/data/final_fit.json`, `holdout.json`, `light_check.json`, `dr4_forecast.json`, `period_scan.json`. Scripts: `searches/TTS-0074/scripts/` (`period_scan.py`, `final_fit.py`, `holdout.py`, `light_check.py`, `dr4_forecast.py`, `case_figs.py`).
- Literature look-up: `literature/literature_lookup.json`.
- Nothing has been sent outside the project.
