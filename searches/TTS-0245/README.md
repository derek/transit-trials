# TTS-0245: Curiosity C-0011, a pulsating star that eclipses (TIC 53417999)

**Result: explained as two stars eclipsing each other; which of them pulses is not measured.** TIC 53417999
(HD 295284, an F0 star, Tmag 9.9) is not on any eclipsing-pair list we could read, but it does not need one: Gaia DR4
already fits it a 14.655-day spectroscopic orbit that is tilted 88 degrees (edge-on), and the speed swing of that orbit
(31.5 km/s) needs a companion of about 0.65 Sun masses (assuming the host weighs 1.8 Suns, our assumption). A star of
that size passing in front gives the 4-5% eclipse; the star behind it giving the 1% one. The pulsations (a fast 85-minute
rhythm and a slow 10-hour one, both in two TESS sectors) are real, but the one test of whether they dim during the
eclipse could not tell. Planet verdict unchanged: ruled out (TTS-0216). Nothing here is a planet candidate.

Run 7 Dec 2026, about 5:40 to 6:00 PM Pacific, DIPLO 0.13.0 pinned
(the analysis here is our own short scripts, no DIPLO gate), light curves from NASA TESS-SPOC (sectors 6, 30 min cadence;
33, 10 min cadence) through `lccache`, loaded by `scripts/s01_load.py`.

## The two questions (C-0011)

**1. Is it on an eclipsing-pair list we had not read? No.** Checked this run (`data/prefilter.csv`, plus the direct
queries below): VSX (VizieR Harvard copy) has only the Gaia DR3 classifier's guess, "DSCT|GDOR|SXPHE" (a pulsator);
Gaia DR3 eclipsing-binary table, ASAS-SN, ZTF (Chen+2020) and ATLAS (Heinze+2018): no row within 10 arcseconds, of any
type; SIMBAD (Harvard copy answered; Strasbourg gave 404) lists it as an ordinary star "*", F0; the literature look-up
(`literature/literature_lookup.json`, SIMBAD names and references, ADS full text for 7 names and ids, 17 VizieR tables)
found four general catalogues (Henry Draper charts, stellar diameters, a young-star map, a mid-infrared catalogue) and no
paper about the star itself. "Nothing found" is not proof that it is new. What *is* listed: Gaia DR4's own orbit
(`AstroSpectroSB1`, 14.655334 d), at exactly the eclipse period. So the binary is known to Gaia; the eclipses and
pulsations are not on any list we read.

**2. Do the pulsations dim during the eclipse? Inconclusive.** Out of eclipse both sectors show the same four pulse
rhythms (`data/pulse_in_eclipse.json`; sector 33 with 10-minute data): 17.52 and 16.90 cycles a day (82 and 85 minutes),
1.4-1.5 parts per thousand tall, and 2.37 and 1.80 cycles a day (10 and 13 hours), 0.6-1.5 tall; a hybrid of a fast and
a slow pulsator. We fitted those rhythms outside the eclipse, then asked how strong they are inside the 7-hour window
around each eclipse (1 = unchanged, 0 = gone), with the eclipse itself fitted as a smooth curve:

| Window | Pulse strength | Note |
|---|---|---|
| Primary eclipse, sector 33 (10 min) | 0.89 ± 0.52 | one eclipse, 40 points |
| Primary eclipse, sector 6 (30 min), 2 eclipses | 0.60 ± 0.31 and -0.17 ± 1.05 | 12 points each |
| Secondary eclipse, sector 33 | 1.11 ± 0.14 and 0.25 ± 0.28 | the second is low |
| 281 random windows without an eclipse (sector 33) | mean 1.01, 95% range 0.65-1.42 | the control |

Every primary-eclipse value sits inside the range chance gives, and the errors are so wide that "unchanged" and "much
weaker" both fit. One secondary window (0.25) is outside the control's range; with 1 in 40 expected by chance in each
direction it is a note, not a result (pulsation strength can also vary on its own). So: **which star pulses is not
measured.** More eclipses seen in 10-minute data would settle it; TESS has only one sector like that for this star.

## What it is (`data/gaia_orbit_check.json`, `data/analysis.json`)
- The eclipses: primary 4.5-5% deep (TTS-0216: 4.0-5.0% on 3 passes), about 5 hours long; second eclipse 0.7-1.1% at
  0.461 of the orbit (this run's folds: deepest hour 1.1%). The depth ratio says the companion is much dimmer and smaller.
- Gaia DR4 orbit: K1 31.5 km/s, eccentricity 0.114 ± 0.017, tilt 88 ± 5 degrees, 25 speed measurements, significance 14.
  Mass function 0.046 Suns; with an assumed 1.8-Sun host, the companion is about 0.65 Suns, a K or M dwarf.
- The orbit predicts the second eclipse at 0.449 of the orbit; seen 0.461, 1.6 times Gaia's error away. The shape of the
  orbit and the eclipses agree.
- On this star, not a neighbour: the brightest other TIC star within 65 arcseconds (TIC v8.2, VizieR Harvard copy) is
  3.8 magnitudes fainter and about 60 arcseconds (3 pixels) away. Even if it vanished completely it holds about 3% of
  the target's light, less than the 4.5-5% eclipse, and at that distance most of it falls outside the aperture. No
  pixel test was run.
- Not run: ASAS-SN or ZTF light curves, Gaia DR4 epoch photometry, TRICERATOPS (nothing planet-like to vet).

## Curiosity follow-up
C-0011, TIC 53417999: **explained** (an eclipsing pair on a known Gaia spectroscopic orbit, with a pulsating F star).
Planet verdict unchanged, ruled out. Verdict rows: run `2026-12-08_curiosity-C-0011_a55c86` (`scripts/s05_verdicts.py`;
the `vet.secondary` row's value column holds the phase 0.461, not a sigma). The pulse question is left open in the
yaml's outcome line; if someone wants to settle it, TESS sectors observed since 33 would help (not checked).

## Hunch
Hunch, not a finding: none this run.

## Suggested test improvements
none
