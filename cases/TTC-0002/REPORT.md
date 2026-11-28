# TIC 55369219 (HD 34001, Metronome): eclipsing pair with a third star on a 623-day orbit, fully modelled

**Status: survives (vetted). The third star is not reported anywhere. Updated 28 Nov 2026 with a full three-star gravity model (below); the earlier tests follow.**

## The three-star model (28 Nov 2026), in plain words
One computer model follows all three stars under gravity and predicts the brightness during every eclipse. It was fitted to 16,329 brightness measurements in 327 eclipse windows from 30 TESS sectors (2018 to 2026), with Gaia's measurement of the two eclipsing stars' speeds as a check on their masses. Code, data and method notes: [`orbit-model/`](orbit-model/README.md). Every number below is recomputed in `orbit-model/data/headline.json`.

- **The eclipsing pair:** two similar stars, a little hotter and heavier than the Sun (about 1.36 and 1.18 Suns, 1.55 and 1.32 times the Sun's width), circling each other every 3.959 days. We see their orbit almost edge-on (81.6 degrees), so each star only grazes the other: the eclipses are V-shaped and 7.3% and 7.5% deep.
- **The third star:** about **1.05 times the Sun's mass** (95% range 1.01 to 1.08; 0.99 to 1.05 across the sensitivity tests below). This is not a minimum: the model measures the tilt of its orbit. It circles the pair every **622.8 days** (1.71 years; ±0.2) on a moderately oval orbit (eccentricity 0.28), about 2.2 times the Earth-Sun distance from it.
- **Both orbits lie almost in one plane** (about 2 degrees apart). That is why the eclipse depths have not changed in 7 years: a tilted third star would slowly turn the pair's orbit and change them.
- **Why the eclipses run early and late.** Most of the ±6-minute swing is light-travel time: the pair is 2.2 AU nearer and farther from us at different points of its loop round the third star. About ±1.7 minutes is the third star's pull speeding up and slowing down the pair's own orbit. The model computes both from the same gravity; that second part is what fixes the third star's mass instead of only a lower limit.

## How we tried to prove it wrong (28 Nov 2026)
| Test | Result |
|---|---|
| No third star at all | On the 2025-26 eclipses (unseen, below) a two-star model is off by 2.5 minutes on average; the three-star model by 0.18 |
| **Predict the future, from scratch.** Only 2018-2023 eclipses used; the orbit searched from 40 random starts; nothing fitted to the later data | The 119 eclipses of 2025-26 were forecast to 0.18 minutes (11 seconds) on average, worst 0.55 minutes, against a measuring error of 0.15 minutes; the pair alone would be off by 2.5 minutes. The best answer on the training years was the counter-rotating version; the same-direction one forecast the new data equally well (score 8,284 against 8,302). `orbit-model/data/holdout.json` |
| Other orbits that fit? 240 timing-only fits from random outer orbits, 22 full fits | Every good answer has a 622-628-day outer orbit and a third star of 1.0-1.4 Suns. Four full fits reached the same best answer; the next different answer fits much worse (fit score 22,532 against 19,205). `orbit-model/data/restarts.json` |
| Counter-rotating version (same flat plane, third star going round the other way) | Fits slightly worse (19,239 against 19,205) with the same period, mass and Gaia forecasts. Not ruled out; Gaia DR4's orbit direction would settle it |
| Sensitivity, 8 fits started away from the best fit (all moved): the same set-up; other limb darkening; straight-line and cubic baselines; the star's own brightness changes removed first; a brightness prior on the third star; third light held at 16%; Gaia's speed measurements given three times less weight | Third star 0.99 to 1.05 Suns, outer period 622.6 to 622.9 days, eccentricity 0.282 to 0.284, tilt between the orbits 1.7 to 2.3 degrees. `orbit-model/data/sensitivity_moved.json` |
| **The pulsation.** A 2025 study (Kliapets et al.) lists the star as a likely pulsating star with signals at 0.50 and 8.59 cycles per day | The 0.50 signal is exactly twice the orbit frequency: the two stars' tidal stretching, not pulsation. Nothing at 8.59 in 30 sectors (under 8 parts per million). What is left is slow wandering light (2-8 days, up to 0.02%), probably spots; removing it moves the third star by 0.006 Suns. `orbit-model/data/pulsation.json` |
| Run the model backwards to Gaia DR3 (2014-2017), using Gaia's real viewing times and directions | Gaia's curved-path numbers (acceleration and its change) are matched in size if the third star gives about 7% of the light; the match is not perfect (see below). `orbit-model/data/gaia_scan.json` |

**Error bars.** A long sampling run (14,280 steps, 40 walkers, about 2.5 hours) had not fully settled: the walkers were still drifting together (split R-hat up to 1.76, about 10 autocorrelation times kept). Its ranges agree with the quick error bars from the fit and with the spread of the sensitivity tests, and every forecast uses the widest of the three. `orbit-model/data/posterior_summary.json`

## The one open question: how bright is the third star?
An ordinary 1.05-Sun star would give about 15% of the system's light. Three checks disagree:
- **The eclipse shapes** prefer almost no extra light; holding it at 16% makes the fit clearly worse (fit score 19,749 against 19,205). But with grazing eclipses, extra light trades off against the stars' sizes and how their discs darken towards the edge, so this check is the weakest of the three.
- **The total brightness** at Gaia's distance is 19% to 37% more than the pair's sizes and temperature can supply (the range is the uncertain temperature, 6,400-6,900 K). `orbit-model/data/brightness_check.json`
- **Gaia DR3's curved path** fits best with about 7% (95% range 0 to 13%) and badly with 15% or more. Gaia's own fit quality for this star is poor, so this is a hint, not a measurement.

So the third star may be dimmer than a normal 1.05-Sun star: for example a white dwarf, or two smaller stars orbiting each other (which would make this a four-star system). It is not a black hole: the lightest known black holes are about 3 Suns. None of this changes the masses or orbits. **Gaia DR4 should settle it**, because the size of the wobble it sees depends directly on the third star's light (below).

## What we expect to see (dated 28 Nov 2026, before Gaia DR4)
- Gaia DR4 (2 Dec 2026): an orbit of 622 to 624 days for the system's light centre, nearly edge-on, eccentricity 0.28 to 0.31.
- The wobble's size (half the long axis of the loop): 1.2 to 2.2 milliarcseconds, most likely 1.6 (the third star giving about 7% of the light, as Gaia DR3 hints); 2.1 if it is dark; 1.0 or less if it is an ordinary star (15% or more).
- The pair's average speed towards and away from us swings by 11.2 to 11.9 km/s either side of its mean over the 623 days, whatever the third star's light.
- The eclipses keep to the model's timetable: in mid-2027 they arrive 5.0 to 6.1 minutes later than the straight-line schedule of 2018-2026.
Exact ranges are in `orbit-model/data/predictions.json` and `gaia_scan.json`, and on the case page.

## Earlier results (24-26 Nov 2026)
### What it is
Two stars hotter than the Sun (about 6,700 K) eclipsing each other every **3.959 days**, about 940 light-years away (287 pc). Catalogues list half that period; Gaia's own orbit for the pair (3.95897 d) confirms the longer one. The eclipses run 5 minutes early and late in a clean cycle of **623 days** (1.7 years), with both kinds of eclipse moving together. That is what a third star in a 623-day orbit does.

### How we tested it (26 Nov 2026)
| Test | Result |
|---|---|
| Re-timed from scratch (30 sectors, 348 eclipses) | 4.9 min, 623 d, e = 0.30: same as 24 Nov |
| Biggest wobble this star's own noise can fake (12 trials) | 0.36 min, vs 16 min real (47×) |
| Hidden fake wobbles at full, half, quarter size | All found, size within 2%, period within 0.5% |
| Pure noise | Flat |
| Primary vs secondary | Move together (differ by ≤0.4 min) |
| On the right star? Pixel test, 4 sectors | On target (0.8 ± 0.2"); no Gaia star within 100" is bright enough to cause the dip |
| Independent evidence | Gaia DR3 acceleration solution (significance 42), RUWE 4.3 |
| Already known? | 14 papers in SIMBAD (surveys and catalogues); no third-star claim |

### Caveats (26 Nov, before the model)
- If the wobble were pure light travel, the third star would be at least ~1 solar mass. The direct gravity effect is about as big at this orbit size, so treat the mass as rough.
- Best next check: Gaia DR4 (2 Dec 2026). A 623-day orbit fits well inside DR4's span, so its data could show the third star's pull directly.

## Files
`orbit-model/` holds the 28 Nov model (scripts, data, figures; [README](orbit-model/README.md)).
`figures/TIC55369219_etv_retest.png`, `figures/TIC55369219_timing_2026-11-24.png`. Data and code: [`searches/TTS-0002/stellar-retest-2026-11-26/`](../../searches/TTS-0002/stellar-retest-2026-11-26/).
