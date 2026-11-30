# TIC 300560295 (TYC 9179-1083-1): three stars, fully modelled

**Status: survives (vetted), a candidate triple. The third star is not reported anywhere. Updated 26 Nov 2026 with a full three-star gravity model and a long sampling run, and 28 Nov 2026 with four extra tests (below).**

## What it is, in plain words
Three stars, about 800 light-years away.

- **Two small, cool stars** (about 0.75 and 0.55 times the Sun's mass) circle each other every **10.294 days** on a strongly oval orbit. Once per orbit the smaller one passes in front of the larger (the deep eclipse); 8.3 days later it passes behind (a much shallower eclipse that had not been noticed before).
- **One Sun-like star** (about 1.11 Suns) is the third body. It gives **82% of the light**, so it is the star everyone has been looking at. The pair and this star circle each other every **5.82 years**, about 4.3 times the Earth-Sun distance apart.
- The two orbits are **tilted about 51 degrees** to each other. Because of that tilt, the bright star's pull is slowly turning the pair's orbit towards us: both eclipses get deeper every year.

All numbers are in `orbit-model/data/headline.json` (made from the raw fit outputs).

## Two things we had wrong before
1. **The period.** The 2022 TESS eclipsing-binary catalogue lists 20.588 days, and we used that. Eclipses 20.588 days apart and the ones in between are identical in time, depth and width, in every season. They are the same eclipse: the true period is half, 10.294 days. Our earlier test "primary and secondary eclipses move together" was therefore comparing an eclipse with itself, and proved nothing. The real second eclipse sits at phase 0.81 and does **not** move with the first: the gap between them changed by up to 36 minutes. That difference is the fingerprint of a third star's gravity, so the conclusion stands, on better evidence.
2. **Which star is which.** We assumed the eclipsing pair was the bright star and the third body a faint extra. It is the other way round. The eclipses are too short for two Sun-like stars, and a model with little extra light fits far worse (fit score 21,140 against 13,036; lower is better).

## The model
One computer model follows all three stars under gravity (no shortcuts such as "light-travel time only") and predicts the brightness during every eclipse. It has 18 numbers (masses, sizes, both orbits, brightness shares) and was fitted to 12,136 brightness measurements in 169 eclipse windows from 42 TESS sectors, 2018 to 2026.

| Quantity | Value | Note |
|---|---|---|
| Pair's orbit | 10.29416 days, eccentricity 0.532 | very oval |
| Pair's masses | 0.75 ± 0.03 and 0.55 ± 0.03 Suns | sizes 0.69 and 0.53 Suns |
| Third star | 1.11 ± 0.03 Suns, 82% of the light | not a minimum: the tilt is measured |
| Outer orbit | 5.82 ± 0.02 years (2,127 ± 5 days), eccentricity 0.09 | 4.35 AU |
| Tilt between the orbits | 50.6 ± 0.5 degrees | |
| Deep eclipse | 2.4% (2018) to 4.5% (2026) of total light | |
| Shallow eclipse | 0.17% (2018) to 1.2% (2026) | |

Uncertainties are from a sampling run of 14,680 steps with 40 walkers (about 39 independent stretches after discarding the first half; the two halves agree to 1%), plus the shift seen when the assumed limb darkening is changed. The first, short run (1,470 steps) gave the same values within their errors; the larger star of the pair moved from 0.76 to 0.75 Suns.

**Earlier listings of the dips (checked 26 Nov 2026).** The 10.29-day dips were already listed three times: as an eclipsing binary by Chakraborty et al. (2020), and as a planet candidate on ExoFOP's community list (2019, about 18 Earth radii) and in the DTARPS-S survey (about 24 Earth radii) (Melton et al. 2024, candidate 334). So the 10.29-day period is not new; only the 2022 eclipsing-binary catalogue had it doubled. None of the three mentions the second eclipse, the deepening or a third star. Our model shows the dips are eclipses by a small star, not a planet. Sources: `orbit-model/data/headline.json` (`prior_listings`).

The masses rest on one assumption: the two cool stars follow the usual size-for-mass relation of ordinary dwarf stars (allowed to be off by 8%). The data pin the sizes to about 3% either way. **Corrected 28 Nov 2026:** this paragraph used to say the assumption "is doing little work". A test that removes it (below) shows that is true for the periods, tilts, sizes and eclipse forecasts, but not for the masses: without it the data cannot say how the pair's mass is split between its two stars, and the third star comes out at 1.21 Suns, not 1.11. No spectra of the pair exist; a few would remove the assumption.

## How we tried to prove it wrong (26 Nov 2026)
| Test | Result |
|---|---|
| No third star at all | Fit score 204,099 against 13,036. Ruled out |
| Predict the future: fit 2018-2023 only, forecast 2025-26 | Redone from scratch on 28 Nov 2026 (below): deep eclipses forecast to 1.4 minutes and shallow ones to 1.6 minutes (the swing is 36), depths to within 2%. The first version (1.5 and 1.7) started from a fit that had seen all the data |
| Run the model backwards to 2014-2017 and compare with Gaia, which the fit never saw | Curvature of the path: 7.2 predicted, 7.4 measured (milli-arcseconds per year²). Change in sky motion between Gaia's 2nd and 3rd releases: 3.7 predicted, 3.5 measured. Velocity swing of the bright star: 16 km/s predicted, 15 measured |
| Third star's mass from gravity vs from its brightness | 1.11 against 1.09 Suns; the two were not tied together in the fit. GALAH's spectrum independently says a 5,924 K dwarf of about 1 Sun |
| Other orbits that fit as well? 11 random restarts | 3 returned to the same answer. One other orientation exists, clearly worse (16,183) |
| Odd against even eclipses | Identical, which is what fixed the period |
| Earlier tests (noise ceiling, hidden-wobble recovery, pixels, literature) | Unchanged, see case page |

Not perfect: the model's forecast of how fast Gaia's curvature changes is 5.3 against a measured 6.0, and one GALAH velocity is 2 km/s further from Gaia's average than predicted (measurement error 1.2). Neither is a contradiction, but both are worth re-checking with Gaia DR4.

## Four extra tests before archiving (28 Nov 2026)
Run on a fresh rebuild of the eclipse data (the same 169 windows and 12,136 points; the best fit scores 12,971 on it, against 13,036 on the original, a 0.5% difference). Scripts: `orbit-model/scripts/holdout_scratch.py`, `sens_moved.py`, `wide_period.py`, `gaia_band_share.py`.

| Test | Result |
|---|---|
| Predict the future, from scratch. Only 2018-2023 eclipses; a two-star fit from generic values, then 24 three-star fits from random outer orbits. Nothing fitted to the 2025-26 data is used | The fit that matches 2018-2023 best forecast the 18 deep eclipses of 2025-26 to 1.4 minutes (worst 2.0) and the 19 shallow ones to 1.6 minutes (worst 4.5), depths within 2%. Fit score on the unseen data 3,397 for 2,664 points; a two-star model scores 129,118. The rival orientation fits 2018-2023 worse (10,712 against 10,137) and fails on the unseen data (about 30,000). `orbit-model/data/holdout_scratch.json` |
| Any other outer period? Period held at 18 values from 2 to 16 years, all else refitted, three starts each (the first search covered 4.1 to 8.8 years) | One minimum, at 5.8 years. 275 to 460 worse at 5.5 and 6.2 years; at least 1,200 worse beyond 5.2 to 6.6 years. `orbit-model/data/wide_period_scan.json` |
| Sensitivity to the dwarf-star assumption, started away from the best fit (three pushed starts each). The earlier versions ended exactly where they started, so they count as not measured | Same assumption (control): returns to the best fit. Twice as loose: masses up by 0.02 to 0.03 Suns, inside their errors. Removed: fit score 3 lower; sizes, outer period (0.5 days), tilts (50.0 against 50.6 degrees) and the 2030 depth unchanged; the larger cool star's mass runs to the lower limit allowed (0.3 Suns), so the split of the pair's mass is not measured; third star 1.21 Suns; velocity swing 11.9 km/s. `orbit-model/data/sensitivity_moved.json`, `sens_moved_forecasts.json` |
| How much of Gaia's light is the bright star's? Calculated from the stars' colours instead of assumed | 85.5% (84 to 87%), against 82% in the TESS band. The loop Gaia should see is 6.6 to 7.5 milliarcseconds, most likely 7.0. `orbit-model/data/gaia_band_share.json` |

A side finding: the fitting code's built-in limits (each cool star at least 0.5 Suns, brightness ratio at least 0.2) act as hidden assumptions. The sensitivity test widened them; the from-scratch hold-out fit ended on the brightness-ratio limit.

## What could not be checked
Older photometry would test whether the eclipses really were absent before about 2005, as the model says. SuperWASP's public archive has only 6 points for this star, the ASAS-SN server returned an empty file, ZTF does not cover this part of the sky and Gaia DR3 has no epoch photometry for it. Recorded as not measured.

## Predictions (ways to prove it wrong later)
- Deep eclipse about 5.7% and shallow about 1.7% by 2030; the deep one peaks near 9% around 2045.
- Gaia DR4 (2 Dec 2026) should show a 5.8-year orbit of the star's light centre, a loop 6.6 to 7.5 milliarcseconds in size (most likely 7.0), tilted 108 degrees to the sky or its mirror image, 72. Changed twice on 28 Nov 2026, before the release: this line first said "about 4.3 AU across", which is the distance between the stars, not the size of the loop Gaia sees; then 6.2 to 7.1, whose low end used the stars' light shares in the TESS band, not Gaia's (numbers in `orbit-model/data/predictions.json` and `gaia_band_share.json`).
- The bright star's velocity should swing by 11.1 to 11.9 km/s either side of its average over 5.8 years (first stated as 11.1 to 11.8; widened 28 Nov 2026 to include the fit without the dwarf-star assumption).
- A table of the predicted time and depth of every eclipse from August 2026 to February 2031: `orbit-model/data/eclipse_forecast_2026-2031.csv` (allow a few minutes; the spread in the file is the fit's own, about 1 to 3 minutes).
- Over about 1,050 years the pair's orbit should breathe between eccentricity 0.46 and 0.60 (a Kozai-Lidov cycle). Nobody will check this one.

## Archived record
The model, eclipse timings, test results and forecasts above were archived on Zenodo on 30 Nov 2026, two days before Gaia DR4: https://doi.org/10.5281/zenodo.24675348 (version 1.0). Derek Gathright published it.

## Files
`orbit-model/` holds scripts, data and figures ([README](orbit-model/README.md)). Earlier work: [`searches/TTS-0002/`](../../searches/TTS-0002/), [`searches/TTS-0002/stellar-retest-2026-11-26/`](../../searches/TTS-0002/stellar-retest-2026-11-26/).
