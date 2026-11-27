# TIC 300560295: a tilted triple star whose eclipses are switching on

Derek Gathright (derek.gathright@gmail.com) · draft of 26 November 2026

**Status: draft, kept in this repository. It has not been submitted to a journal, preprint server or catalogue, and there is no plan to submit it.** The analysis was carried out by an AI assistant (Claude, by Anthropic) at the author's request, using public data only. The system is a triple-star *candidate* until an independent group or a refereed paper confirms it.

Known gaps:

- A spectrum of the system would replace the one modelling assumption (that the two small stars are ordinary dwarfs). None exists in public archives.
- The reference list was taken from NASA ADS records and has not been checked against the publishers' pages.

## Abstract

We report that TIC 300560295 (TYC 9179-1083-1), previously listed as a 10.29-day eclipsing binary and as a transiting-planet candidate, is a hierarchical triple-star candidate with strongly tilted orbits. A three-body photodynamical model fitted to 169 eclipses in 42 TESS sectors (2018 to 2026) gives an eclipsing pair of cool dwarfs (0.75 ± 0.03 and 0.55 ± 0.03 M☉) on an eccentric 10.294-day orbit (e = 0.532), bound to a Sun-like star of 1.11 ± 0.03 M☉ that supplies 82% of the light. The outer orbit has a period of 5.82 ± 0.02 yr and is inclined 50.6° ± 0.5° to the inner one. The resulting precession has deepened the primary eclipse from 2.4% to 4.5% in eight years and made a secondary eclipse appear. A model without a third body is excluded (χ² = 204,099 against 13,036 for 12,136 points). A model fitted to 2018 to 2023 only predicts the 2025 to 2026 eclipse times to 1.5 minutes. Integrated backwards, the model reproduces the Gaia DR3 astrometric acceleration and radial-velocity scatter, which were not used in the fit. The model predicts that eclipses began around 2005 and will peak near 9% depth around 2045.

## 1. Introduction

Most close binary stars have a distant third companion. When the third star's orbit is tilted against the binary's, its pull slowly turns the binary's orbital plane. If the binary eclipses, the eclipses then change depth over years, and can appear or vanish entirely. Such systems let the full three-dimensional geometry and the masses be measured from photometry alone, and they test the von Zeipel-Kozai-Lidov theory of how tilted triples evolve.

Systems where this has been modelled in full remain few. Borkovits et al. (2015) analysed eclipse timing in eccentric *Kepler* binaries with close companions. Borkovits et al. (2022) modelled four *Kepler* triples with changing eclipse depths, two of them strongly tilted (mutual inclinations 39° and 56°). Borkovits et al. (2020) reported the first two such systems found with TESS.

TIC 300560295 (TYC 9179-1083-1, *T* = 10.8, 256 pc) lies in the TESS southern continuous viewing zone. Its eclipses are not new. Chakraborty et al. (2020) listed a 10.292-day periodic signal classed as an eclipsing binary. A community ExoFOP entry (CTOI 300560295.01, 2019) and the DTARPS-S survey (Melton et al. 2024, candidate 334) listed the same 10.29-day dips as a transiting-planet candidate of about 24 Earth radii. The TESS eclipsing-binary catalogue (Prša et al. 2022) lists it at 20.588 days, twice the true period. None of these mentions a second eclipse, a change in depth, or a third star.

We show that the dips are grazing eclipses of two cool dwarfs that orbit a brighter, Sun-like star every 5.8 years on a strongly tilted orbit, and that one gravity model of the three stars reproduces every eclipse TESS has recorded.

## 2. Data

The fit uses 42 sectors of TESS 2-minute SPOC photometry from 2018 to 2026, containing 169 eclipses: 82 deep and 87 shallow. Each eclipse was cut out with its surroundings, normalised to the local out-of-eclipse level and binned to 6 minutes, giving 12,136 points. Mid-eclipse times have a median uncertainty of 0.4 minutes for the deep eclipse and 2.0 minutes for the shallow one.

Three things are visible before any modelling:

- Eclipses 20.588 days apart and those in between agree in time, depth and width in every season (largest difference 1.9σ). The period is 10.294 days.
- A second, shallower eclipse sits at phase 0.81, so the orbit is strongly eccentric.
- Both eclipses deepen: the deep one from 2.4% to 4.5% of the total light between 2018 and 2026, the shallow one from 0.17% to 1.2%. The deep eclipse arrives up to 36 minutes early or late, and the interval to the shallow eclipse changes by a similar amount.

Gaia DR3 was held back as an independent test. It reports RUWE 8.4, a nine-parameter acceleration solution and a radial-velocity spread of 15.3 km/s over 16 visits (2014 to 2017). GALAH DR3 gives one spectrum, of a 5,924 K dwarf. Older ground-based photometry could not be used: SuperWASP holds 6 points, the ASAS-SN server returned an empty file, ZTF does not cover the field and Gaia DR3 has no epoch photometry for this star. These are recorded as not measured.

## 3. Model

We integrate three point masses under Newtonian gravity (REBOUND, WHFast, 0.1-day steps, checked against the IAS15 integrator to 0.6 s). At each eclipse window the pair's relative position and velocity are taken from the integration, advanced along the osculating Kepler orbit inside the window, and corrected for light-travel time across the outer orbit. The light lost is computed for two limb-darkened discs (quadratic law, coefficients 0.47 and 0.19), with the third star adding constant light. The eclipse code agrees with `batman` to 1 part in 10⁸.

The model has 18 free parameters: three masses, two radii, the pair's flux ratio, the third-light fraction, and the elements of both orbits. Photometry alone fixes the pair's sizes only relative to their separation, so we add one assumption: the two eclipsing stars follow main-sequence mass-radius and mass-luminosity relations, with 8% and 0.3 mag of freedom. Removing or doubling that freedom leaves the best fit unchanged. The third star's mass is not tied to its brightness.

The outer orbit was first located with a coarse search from 160 random starts on the eclipse times and depths, then all parameters were refined by least squares on the photometry. Per-point errors come from the scatter outside eclipse, scaled by 1.04 so the best fit has reduced χ² of 1. Uncertainties are from affine-invariant ensemble sampling (emcee, 40 walkers, differential-evolution moves).

## 4. Results

One model fits all 169 eclipses with χ² = 13,036 for 12,136 points. Values are posterior medians with 16th to 84th percentile ranges from 14,680 steps of 40 walkers, first half discarded (at least 39 autocorrelation times; split R-hat 1.01). The third star's mass uncertainty includes the limb-darkening shift.

| Quantity | Value |
| --- | --- |
| **Eclipsing pair** | |
| Period (days) | 10.29427 (osculating, at BJD 2459680) |
| Eccentricity | 0.5316 ± 0.0003 |
| Argument of periastron (°) | 17.3 ± 0.1 |
| Inclination (°), 2022 | 87.08 ± 0.01 |
| Semi-major axis (R☉) | 21.8 ± 0.2 |
| Masses (M☉) | 0.75 ± 0.03 and 0.55 ± 0.03 |
| Radii (R☉) | 0.69 ± 0.02 and 0.53 ± 0.02 |
| Flux ratio, TESS band | 0.24 ± 0.03 |
| **Third star** | |
| Mass (M☉) | 1.11 ± 0.03 |
| Share of TESS-band light | 0.824 ± 0.006 |
| **Outer orbit** | |
| Period (days) | 2,127 ± 5 (5.82 ± 0.02 yr) |
| Eccentricity | 0.087 ± 0.003 |
| Semi-major axis (AU) | 4.34 ± 0.04 |
| Inclination (°) | 108.4 ± 0.2 |
| Mutual inclination (°) | 50.6 ± 0.5 |

The bright star that dominates every catalogue entry is the third body, not a member of the eclipsing pair. Because the outer orbit's inclination is measured, 1.11 M☉ is a mass and not a minimum mass. A main-sequence star with the third light's brightness would have 1.09 M☉, and the GALAH spectrum gives 5,924 K, both in line with the dynamical value.

## 5. Tests

Each test targets one way the model could be wrong.

| Test | Result |
| --- | --- |
| No third star | χ² = 204,099 against 13,036. Excluded |
| Little third light (10% instead of 82%) | χ² = 21,140. Excluded: the eclipses are too short for two Sun-like stars |
| Hold-out: fit 2018 to 2023, forecast 2025 to 2026 | Deep eclipse times to 1.5 min rms, shallow to 1.7 min, against a 36-minute swing; depths within 2% |
| Hold-out without a third star | χ² = 128,949 against 3,476 on the 2,664 held-out points |
| Gaia DR3 acceleration, 2014 to 2017 (not fitted) | 7.2 ± 0.1 predicted, 7.4 mas/yr² measured |
| Gaia DR2 to DR3 proper-motion change (not fitted) | 3.7 predicted, 3.5 mas/yr measured |
| Gaia radial-velocity spread (not fitted) | 16.1 predicted, 15.3 km/s measured |
| Other solutions: 11 random restarts | 3 return to the same orbit; one other orientation exists at χ² = 16,183 |
| Priors removed or doubled | Best fit unchanged |

Two comparisons are weaker and are listed under Caveats.

## 6. Discussion

**The eclipses are a recent and temporary sight.** The third star's pull is turning the pair's orbital plane through our line of sight. Run backwards, the model gives no eclipses before about 2005. Run forwards, the deep eclipse peaks near 8.9% around 2045, when the pair is seen almost exactly edge-on and the smaller star is fully hidden at the shallow eclipse (3.2%). After that the eclipses fade again. An interactive version of this geometry is on the [case page](https://derek.io/transit-trial/cases/tic-300560295/).

**A tilted, eccentric triple.** With a mutual inclination near 51°, above the 39° threshold, the system is in the von Zeipel-Kozai-Lidov regime. A 30,000-year integration of the best fit shows the pair's eccentricity cycling between 0.46 and 0.60 about every 1,050 years. The outer-to-inner period ratio is 207, so the system is comfortably stable.

**The earlier planet-candidate listing.** The dips listed as a planet candidate on ExoFOP and in DTARPS-S are the deep eclipse of this pair. A planet is ruled out as their cause: there is a secondary eclipse, the depth has doubled in eight years, and the eclipse shapes need two stars of 0.69 and 0.53 solar radii whose light is diluted by a brighter companion.

**Predictions that can prove this wrong.**

- The deep eclipse reaches about 5.7% and the shallow one about 1.7% by 2030.
- The bright star's radial velocity swings with a semi-amplitude near 11.5 km/s over 5.8 years.
- Gaia DR4 astrometry should show a 5.8-year orbit, about 4.3 AU in total size, inclined 108° to the sky.
- Archival photometry from before 2005, if any can be found, should show no eclipses.

## 7. Caveats

- **No spectra of the pair.** The masses rest on the assumption that the two cool stars are ordinary main-sequence dwarfs. A few spectra showing the bright star's velocity curve would remove the assumption.
- **Limb darkening is fixed.** Using solar values instead of cool-dwarf values moves the third star's mass by 0.015 solar masses, which is included in the quoted uncertainty.
- **Two Gaia comparisons are only fair.** The model predicts the rate of change of Gaia's acceleration at 5.3 against a measured 6.0 mas/yr³, and one GALAH velocity sits 2 km/s further from Gaia's mean than predicted (error 1.2 km/s). The comparison uses simple polynomial fits over Gaia's date range, not Gaia's actual scan pattern.
- **No pre-TESS photometry.** The claim that the eclipses began around 2005 is a model back-cast, not an observation.
- **A second orientation exists** for the outer orbit. It fits clearly worse (χ² = 16,183 against 13,036), but astrometry from Gaia DR4 would settle it independently.
- **Point masses and Newtonian gravity only.** Tides and relativity act far too slowly to matter over eight years, but are not in the long-term integration.

## Data and code

All data are public (TESS via MAST, Gaia DR3, GALAH DR3). Scripts, the fitted eclipse windows, the best fit, thinned posterior samples and every number quoted here are in this repository under `cases/TIC300560295/orbit-model/`, with the headline numbers in `data/headline.json`.

## Acknowledgements

The analysis and a first draft of this text were produced by an AI assistant (Claude, Anthropic) under the author's direction. This work uses data from the TESS mission (NASA), from ESA's Gaia mission and from the GALAH survey, and made use of NASA's Astrophysics Data System, ExoFOP-TESS and VizieR.

## References

- Borkovits, T., et al. 2015, MNRAS, 448, 946. [doi:10.1093/mnras/stv015](https://doi.org/10.1093/mnras/stv015)
- Borkovits, T., et al. 2020, MNRAS, 493, 5005. [doi:10.1093/mnras/staa495](https://doi.org/10.1093/mnras/staa495)
- Borkovits, T., et al. 2022, MNRAS, 515, 3773. [doi:10.1093/mnras/stac1983](https://doi.org/10.1093/mnras/stac1983)
- Buder, S., et al. 2021, MNRAS, 506, 150 (GALAH DR3). [doi:10.1093/mnras/stab1242](https://doi.org/10.1093/mnras/stab1242)
- Chakraborty, J., et al. 2020, MNRAS, 499, 4011. [doi:10.1093/mnras/staa2928](https://doi.org/10.1093/mnras/staa2928)
- Foreman-Mackey, D., et al. 2013, PASP, 125, 306 (emcee). [doi:10.1086/670067](https://doi.org/10.1086/670067)
- Gaia Collaboration, et al. 2023, A&A, 674, A1 (Gaia DR3). [doi:10.1051/0004-6361/202243940](https://doi.org/10.1051/0004-6361/202243940)
- Kreidberg, L. 2015, PASP, 127, 1161 (batman). [doi:10.1086/683602](https://doi.org/10.1086/683602)
- Melton, E. J., et al. 2024, AJ, 167, 203 (DTARPS-S). [doi:10.3847/1538-3881/ad29f1](https://doi.org/10.3847/1538-3881/ad29f1)
- Prša, A., et al. 2022, ApJS, 258, 16. [doi:10.3847/1538-4365/ac324a](https://doi.org/10.3847/1538-4365/ac324a)
- Rein, H., & Liu, S.-F. 2012, A&A, 537, A128 (REBOUND). [doi:10.1051/0004-6361/201118085](https://doi.org/10.1051/0004-6361/201118085)
- Rein, H., & Tamayo, D. 2015, MNRAS, 452, 376 (WHFast). [doi:10.1093/mnras/stv1257](https://doi.org/10.1093/mnras/stv1257)
- Ricker, G. R., et al. 2015, JATIS, 1, 014003 (TESS). [doi:10.1117/1.JATIS.1.1.014003](https://doi.org/10.1117/1.JATIS.1.1.014003)

Reference details were taken from NASA ADS records on 26 Nov 2026.
