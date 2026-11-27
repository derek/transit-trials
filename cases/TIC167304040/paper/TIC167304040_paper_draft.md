# A 26-year eclipse timing baseline reveals a 16-year third-star orbit in TIC 167304040

Derek Gathright (derek.gathright@gmail.com) · draft of 27 November 2026

**Status: draft, kept in this repository. It has not been submitted to a journal, preprint server or catalogue, and there is no plan to submit it.** The analysis was carried out by an AI assistant (Claude, by Anthropic) at the author's request, using public data only. The system is a triple-star *candidate* until an independent group or a refereed paper confirms it.

Known gaps:

- The third star's own light has not been seen directly. Its presence rests on eclipse timing, with support from extra light in the system.
- The masses of the eclipsing pair come from one public spectrum and from a Gaia solution whose period is wrong. A proper velocity curve would replace both.
- The reference list was taken from SIMBAD and NASA ADS records and has not been checked against the publishers' pages.

## Abstract

We report that the eccentric eclipsing binary TIC 167304040 (ASAS J063202-6750.7; period 5.819 days) has a third companion on a 15.9-year orbit. Eclipse times from ASAS-3 photometry (2000 to 2009) and from 40 TESS sectors (2018 to 2026) follow one light-travel-time orbit with a semi-amplitude of 26.5 ± 0.5 minutes, a period of 15.9 ± 0.3 years and an eccentricity of 0.37 ± 0.01 (χ² = 25.8 for 41 degrees of freedom). Primary and secondary eclipses shift together, which rules out a turning orbit as the cause, and a steady period change fits about a hundred times worse. An orbit fitted to the TESS times alone predicts the ASAS times, which it never saw. A public GALAH spectrum resolves the two stars of the pair, 43.6 km/s apart; with the eclipse geometry this gives a pair mass of about 1.9 M☉ (range 1.6 to 2.4), and Gaia's velocity amplitudes agree. The companion then has a minimum mass of about 1.0 M☉ (0.9 to 1.2). A star that massive must add light. The eclipse shapes need extra light, and Gaia's brightness exceeds what the pair alone should give, though the two estimates differ in size. No third set of spectral lines is seen, a test that would only find a slowly rotating star. The model predicts eclipses arriving steadily earlier until about 2030.

## 1. Introduction

When a close pair of stars orbits a distant third star, the pair moves towards and away from us over the long orbit. Its eclipses then arrive early or late by the time light takes to cross that orbit (Irwin 1952). Both the primary and the secondary eclipse shift by the same amount in the same direction. That sets the effect apart from a slowly turning elliptical orbit, which moves the two kinds of eclipse in opposite directions.

TESS measures eclipse times to a fraction of a minute, but it has only watched since 2018. A companion on an orbit longer than about ten years shows up in TESS as a drift that has not yet turned around, and many different orbits fit a drift equally well. Older ground-based surveys are far less precise, but they reach back further. This paper uses one of them to close an orbit that TESS alone could not.

TIC 167304040 (ASAS J063202-6750.7, *G* = 10.6, about 636 pc) lies in the TESS southern continuous viewing zone. It is a known eccentric eclipsing binary with a period of 5.819 days. Kim et al. (2018) listed it in a catalogue of eccentric binaries built from ASAS eclipse timing and reported no third body. It appears in the TESS eclipsing-binary catalogues of Justesen & Albrecht (2021) and Prša et al. (2022), in a list of eclipsing binaries with pulsating components (Shi et al. 2022), and in a recent TESS sample of eccentric binaries (Tang et al. 2025). Gaia DR3 lists it as an eclipsing binary (Mowlavi et al. 2023) and as a double-lined spectroscopic binary (Gaia Collaboration 2023). SIMBAD listed 19 papers for the star on 27 November 2026. None reports a third star.

## 2. Data

**TESS.** We used every available sector from 2018 to 2026 from three reductions: the 2-minute SPOC light curves, the TESS-SPOC full-frame light curves and QLP. That gives 40 sector-by-sector timing points. Where two reductions cover the same sector they agree to 0.1 minutes.

**ASAS-3.** The All Sky Automated Survey (Pojmański 2002) observed the star in the *V* band from late 2000 to late 2009. After quality cuts 999 points remain, each good to about 2%. ASAS times are heliocentric Julian dates in UTC. We converted them to the TESS time system, a correction of about one minute.

**Spectra and astrometry.** GALAH DR3 (Buder et al. 2021) holds one spectrum, taken on 15 January 2017 for the TESS-HERMES programme (Sharma et al. 2018), at a resolving power near 28,000 in four wavelength bands. RAVE DR6 (Steinmetz et al. 2020) holds two lower-resolution spectra, from 2004 and 2010. Gaia DR3 gives the distance, brightness, a double-lined orbit solution and the quality of the single-star astrometric fit.

## 3. Eclipse times

A template of both eclipses was built from the folded 2-minute TESS light curve. For each TESS sector the template was shifted in time to find the best match, giving one timing offset per sector with a floor of 0.3 minutes on the uncertainty. Primary and secondary eclipses were also timed separately in every sector.

A single ASAS point says little, but a season of them fixes the eclipse time. The ASAS data were split into 8 season bins of 67 to 189 points and each bin was matched to the same template, with uncertainties from bootstrap resampling. The eclipses are detected in the ASAS data as a whole at Δχ² = 2,062 against no eclipse. The bins give eclipse times good to 5 to 28 minutes.

The final timing set has 48 points over 26 years, with a gap from 2009 to 2018.

## 4. The outer orbit

We fitted the timing offsets with a straight line (a correction to the mean period and epoch) plus a light-travel-time orbit with five parameters: period, amplitude, eccentricity, orientation and time of closest approach.

| Quantity | Value | Note |
|---|---|---|
| Outer period | 15.9 ± 0.3 yr | 15.5 to 16.3 yr in fake-orbit trials |
| Timing semi-amplitude | 26.5 ± 0.5 min | |
| Eccentricity | 0.37 ± 0.01 | |
| Argument of periastron | 90° | |
| Closest approach | 2006.8, then 2022.7 | |
| Projected size of the pair's orbit, *a*₁₂ sin *i* | 3.18 AU | |
| Mass function | 0.127 M☉ | |
| χ² | 25.8 for 41 degrees of freedom | 48 points |

Uncertainties are the scatter of ten trials in which a fake orbit of the same size was hidden in the residuals at the real observing dates and recovered. They do not include the systematic tests below.

![Eclipse timing 2000 to 2026](../figures/TIC167304040_oc_26yr.png)

*Figure 1. Eclipse timing offsets from 2000 to 2026 with the 15.9-year orbit. Blue: ASAS season bins. Red: TESS sectors. Grey: forecast.*

## 5. Tests of the orbit

| Test | Result |
|---|---|
| Steady period change instead of an orbit (quadratic) | χ² = 29,256 |
| Smooth drift with one more term (cubic) | χ² = 2,635, against 25.8 for the orbit |
| Hindcast: fit TESS only, then score the unseen ASAS points | TESS alone allows any period from about 9 to 80 years. Its best fit (15.8 yr) scores χ² = 13.1 on the 8 ASAS points with nothing adjusted. Every other allowed period scores 40 to 1,000 |
| Ten fake orbits hidden at the real dates | All recovered: 15.5 to 16.3 yr, 25.7 to 27.4 min |
| Leave out each ASAS season bin in turn | 14.9 to 16.2 yr |
| Primary and secondary eclipses timed separately | They move together, to about 1 minute in TESS and within the 10-minute errors in ASAS |
| Largest fake signal from the star's own noise | 1.4 minutes, against 26.5 |
| Pixel position of the eclipses | On the target (0.9 ± 0.1 arcseconds); no Gaia star within 100 arcseconds is bright enough to be the source |

The hindcast is the strongest of these. The TESS data and the ASAS data are independent in instrument, decade and method, and the period was fixed by neither alone: TESS supplies the shape of the recent half-cycle, and ASAS selects which of the allowed periods continues it backwards correctly.

## 6. The eclipsing pair: one spectrum, two stars

The GALAH spectrum was taken 0.34 days before a primary eclipse (orbital phase −0.059), using the eclipse times from Section 4. We cross-correlated each of its four bands with the GALAH spectrum of a sharp-lined single star of similar temperature (GALAH 171228002101151; 6,430 K, line broadening 7 km/s).

All four bands show two line systems (Figure 2):

- a narrow one, with broadening below 5 km/s beyond the template's own, and
- a broad one, 43.6 ± 0.9 km/s away, with a broadening of about 11 km/s.

The quoted error is the scatter between the four bands. One line system fits far worse (χ² above 900 in every band, against 24 to 33 for two).

![Line profile](../figures/TIC167304040_line_profile.png)

*Figure 2. Line profile of TIC 167304040 in the four GALAH bands, 15 January 2017. Black: data. Red: two-star fit. Dashed: each star alone. The dotted line marks the midpoint.*

**The two systems are the two stars of the eclipsing pair.** Three things say so. First, the eclipse fit gives the orbit's eccentricity (0.126) and orientation (147°), and with those the 43.6 km/s separation at this phase implies a full velocity range *K*₁ + *K*₂ of 148 km/s. Gaia DR3's double-lined solution, from 19 separate visits, gives 72.2 ± 1.3 and 73.8 ± 1.3 km/s, a sum of 146.0. Second, taking GALAH's catalogue velocity of 22.4 km/s for the narrow system puts the broad one at 66.0 km/s and their midpoint at 44.2 km/s; Gaia's centre-of-mass velocity is 44.0 ± 0.6 km/s. Third, a separation of 44 km/s is several times too large to be the pair against the third star on a 16-year orbit.

Gaia's solution reports a period of 0.756 days, which does not match the eclipses. Its amplitudes are therefore suspect on their own, and we use them only as a cross-check of the GALAH value.

**Masses and sizes.** With *K*₁ + *K*₂ = 148 km/s and the inclination from the eclipse fit:

| Quantity | Value | Range for ±3 km/s on the separation |
|---|---|---|
| Mass of the pair | 1.9 M☉ | 1.6 to 2.4 (Gaia amplitudes: 1.85) |
| Mass ratio | 0.98 | Gaia amplitudes only |
| Separation of the pair | 17.0 R☉ | 15.8 to 18.1 |
| Radii | 2.3 and 1.4 R☉ | from the eclipse fit's sum and ratio of radii |

The ±3 km/s allowance is our judgement of how far blending of the two profiles could move the separation; it is larger than the band-to-band scatter. A star of 2.3 R☉ that rotates in step with a 5.8-day orbit would show about 20 km/s of rotation, which suits the broad system. The narrow system is sharper than the 12 km/s expected for the smaller star, so that star either rotates more slowly than the orbit or is smaller than the eclipse fit says.

The two RAVE velocities (38.8 ± 1.1 km/s in 2004 and 32.6 ± 2.3 km/s in 2010) are single-star fits to a blended double-lined spectrum at low resolution. We do not use them.

## 7. The third star

**Minimum mass.** The mass function of 0.127 M☉ and a pair mass of 1.9 M☉ give a minimum companion mass of 1.0 M☉ (0.9 to 1.2 over the pair-mass range). It is a minimum because the tilt of the outer orbit is unknown. With a total mass near 3 M☉ the outer orbit is about 9 AU across, or 14 milliarcseconds at this distance, and the outer period is 1,000 times the inner one, so the system is stable.

**Extra light.** A star of a solar mass or more beside a 1.9 M☉ pair cannot be dark, so the system should hold light that is not from the eclipsing pair. Two measurements find it.

- A two-star eclipse model fitted to the TESS light curve wants a third light equal to 30% of the pair's light. Forcing it to zero worsens the fit by Δχ² = 216.
- The radii above and a temperature of 6,440 K give the pair a luminosity of 11.3 L☉ (9.8 to 13.0). Gaia's brightness and distance give an absolute magnitude of *M*_G = 1.54, which is 68% brighter than that (47% to 94%).

Both need extra light. They do not agree on how much. The eclipse model is simple (two spheres, fixed limb darkening) and its third light trades off against the ratio of radii, so we treat this as support for a third source, not as a measurement of its brightness.

**No third set of lines.** A three-star fit to the line profiles does not find a consistent third system: the extra component lands at a different velocity in each band. To measure what the test could have found, we added a copy of the template to the data at the velocity expected for a third star and repeated the fit.

| Fake third star | Found |
|---|---|
| Sharp lines, midway between the pair, 15% of the template's line strength or more | Yes, in all 4 bands |
| Sharp lines, 10 km/s from midway towards the narrow system | Yes, from 15% |
| Sharp lines, 10 km/s from midway towards the broad system | Only from 30% |
| Moderately broadened (about 10 km/s), midway | From 20%, in 3 of 4 bands |
| Strongly broadened (about 30 km/s) | Never |

So a slowly rotating third star with strong lines, sitting midway between the pair's lines at that epoch, is ruled out. A third star that rotates quickly, as many stars somewhat hotter than the Sun do, would not have been seen. For a rapid rotator the test is not measured.

**Gaia astrometry.** Gaia DR3 fits the star's motion well with a single-star model (RUWE 1.12) and gives no acceleration solution. This neither supports nor contradicts a third star: if the companion is about as bright for its mass as the pair, the centre of light barely moves as the two circle each other.

## 8. Predictions that can prove this wrong

- Eclipses should keep arriving earlier until about mid-2030: 16 minutes ahead of the mean schedule by mid-2027 and 26 minutes by 2030, then turn back. TESS re-observes this field most years.
- The centre-of-mass velocity of the eclipsing pair should swing by ±6.4 km/s over 15.9 years. The third star's lines, if they can be found, should swing the opposite way by about 12 km/s or less.
- Gaia DR4 covers 5.5 years, a third of the orbit. Its individual velocities should give the pair's true velocity curve at the 5.819-day period, and its astrometry may show curvature.
- A spectrum taken when the pair's lines are far apart (a quarter of an orbit from eclipse) is the best place to look for a third set of lines between them.

## 9. Caveats

- **The orbit's period rests on the ASAS times**, which are good to 5 to 28 minutes each, and there is a nine-year gap between ASAS and TESS. TESS alone cannot fix the period. Leaving out single ASAS seasons moves it by up to a year.
- **One spectrum.** The pair's mass comes from one velocity separation at one phase close to eclipse, where the two profiles partly overlap and the conversion to a full velocity range is steep (a factor of 3.4). The Gaia amplitudes agree, but come from a solution with the wrong period.
- **The narrow-line velocity is assumed** to be GALAH's catalogue velocity. This affects only the midpoint comparison with Gaia, not the masses.
- **The third star has not been seen directly.** The extra-light estimates disagree by a factor of two, and the search for its lines could only have found a slow rotator.
- **Minimum mass only.** The outer orbit's tilt is unknown.
- **An earlier version of this result quoted a minimum mass of 1.2 M☉.** That assumed a pair mass of 2.4 to 2.8 M☉ from the stars' temperature. The spectrum gives a lower pair mass, and the number here replaces it.
- **Catalogue metallicities are unreliable here.** GALAH and TESS-HERMES fitted the spectrum as a single star, so their line strengths, and the metallicities of −0.96 and −0.58 that follow, are diluted by the other components.

## Data and code

All data are public (TESS via MAST, ASAS-3, GALAH DR3 via Data Central, RAVE DR6, Gaia DR3). Timing scripts, eclipse times, fits and tests are in this repository under `searches/settle-leads-2026-11-27/` (headline numbers in `data/tic167304040/summary.json`). The spectrum analysis is under `cases/TIC167304040/spectrum/` (numbers in `spectro.json`, `ccf_fit.json` and `third_line_injection.json`).

## Acknowledgements

The analysis and a first draft of this text were produced by an AI assistant (Claude, Anthropic) under the author's direction. This work uses data from the TESS mission (NASA), the All Sky Automated Survey, the GALAH survey (through Data Central), the RAVE survey and ESA's Gaia mission, and made use of SIMBAD, VizieR and NASA's Astrophysics Data System.

## References

Listed by ADS bibcode. Details were taken from SIMBAD and ADS records on 27 Nov 2026.

- Buder, S., et al. 2021, MNRAS, 506, 150 (GALAH DR3). 2021MNRAS.506..150B
- Gaia Collaboration, et al. 2023, A&A, 674, A34 (Gaia DR3 stellar multiplicity). 2023A&A...674A..34G
- Irwin, J. B. 1952, ApJ, 116, 211. 1952ApJ...116..211I
- Justesen, A. B., & Albrecht, S. 2021, ApJ, 912, 123. 2021ApJ...912..123J
- Kim, C.-H., et al. 2018, ApJS, 235, 41. 2018ApJS..235...41K
- Mowlavi, N., et al. 2023, A&A, 674, A16. 2023A&A...674A..16M
- Pojmański, G. 2002, Acta Astronomica, 52, 397 (ASAS-3). 2002AcA....52..397P
- Prša, A., et al. 2022, ApJS, 258, 16. 2022ApJS..258...16P
- Ricker, G. R., et al. 2015, JATIS, 1, 014003 (TESS). 2015JATIS...1a4003R
- Sharma, S., et al. 2018, MNRAS, 473, 2004 (TESS-HERMES). 2018MNRAS.473.2004S
- Shi, X.-D., et al. 2022, ApJS, 259, 50. 2022ApJS..259...50S
- Steinmetz, M., et al. 2020, AJ, 160, 83 (RAVE DR6). 2020AJ....160...83S
- Tang, et al. 2025, AJ, 170, 356. 2025AJ....170..356T
