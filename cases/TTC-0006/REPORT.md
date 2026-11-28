# TIC 300560295 (TYC 9179-1083-1): three stars, fully modelled

**Status: survives (vetted), a candidate triple. The third star is not reported anywhere. Updated 26 Nov 2026 with a full three-star gravity model and a long sampling run.**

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

The masses rest on one assumption: the two cool stars follow the usual size-for-mass relation of ordinary dwarf stars (allowed to be off by 8%). The data then pin the sizes to about 3%, so the assumption is doing little work. No spectra of the pair exist; a few would remove the assumption.

## How we tried to prove it wrong (26 Nov 2026)
| Test | Result |
|---|---|
| No third star at all | Fit score 204,099 against 13,036. Ruled out |
| Predict the future: fit 2018-2023 only, forecast 2025-26 | Deep eclipses forecast to 1.5 minutes and shallow ones to 1.7 minutes (the swing is 36), depths to within 2% |
| Run the model backwards to 2014-2017 and compare with Gaia, which the fit never saw | Curvature of the path: 7.2 predicted, 7.4 measured (milli-arcseconds per year²). Change in sky motion between Gaia's 2nd and 3rd releases: 3.7 predicted, 3.5 measured. Velocity swing of the bright star: 16 km/s predicted, 15 measured |
| Third star's mass from gravity vs from its brightness | 1.11 against 1.09 Suns; the two were not tied together in the fit. GALAH's spectrum independently says a 5,924 K dwarf of about 1 Sun |
| Other orbits that fit as well? 11 random restarts | 3 returned to the same answer. One other orientation exists, clearly worse (16,183) |
| Odd against even eclipses | Identical, which is what fixed the period |
| Earlier tests (noise ceiling, hidden-wobble recovery, pixels, literature) | Unchanged, see case page |

Not perfect: the model's forecast of how fast Gaia's curvature changes is 5.3 against a measured 6.0, and one GALAH velocity is 2 km/s further from Gaia's average than predicted (measurement error 1.2). Neither is a contradiction, but both are worth re-checking with Gaia DR4.

## What could not be checked
Older photometry would test whether the eclipses really were absent before about 2005, as the model says. SuperWASP's public archive has only 6 points for this star, the ASAS-SN server returned an empty file, ZTF does not cover this part of the sky and Gaia DR3 has no epoch photometry for it. Recorded as not measured.

## Predictions (ways to prove it wrong later)
- Deep eclipse about 5.7% and shallow about 1.7% by 2030; the deep one peaks near 9% around 2045.
- Gaia DR4 (2 Dec 2026) should show a 5.8-year orbit of the star's light centre, a loop 6.2 to 7.1 milliarcseconds in size, tilted 108 degrees to the sky or its mirror image, 72 (corrected 28 Nov 2026: this line first said "about 4.3 AU across", which is the distance between the stars, not the size of the loop Gaia sees; numbers in `orbit-model/data/predictions.json`).
- The bright star's velocity should swing by ±11.5 km/s over 5.8 years (95% range 11.1 to 11.8).
- Over about 1,050 years the pair's orbit should breathe between eccentricity 0.46 and 0.60 (a Kozai-Lidov cycle). Nobody will check this one.

## Files
`orbit-model/` holds scripts, data and figures ([README](orbit-model/README.md)). Earlier work: [`searches/TTS-0002/`](../../searches/TTS-0002/), [`searches/TTS-0002/stellar-retest-2026-11-26/`](../../searches/TTS-0002/stellar-retest-2026-11-26/).
