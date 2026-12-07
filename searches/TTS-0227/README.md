# TTS-0227: follow-up of curiosity C-0009, the 2.61-day signal on TIC 372850612

**Result: already known, and not a pulsation or spots: it is a pair of near-twin stars eclipsing each other.**
TIC 372850612 (Gaia DR3 5478288617784841216, G 11.1, an F-type star about 424 parsecs away) dims by about 2.6% for
roughly two hours every 1.3065 days. Gaia DR4 already lists it as a double-lined spectroscopic binary: Gaia saw the
light of two stars, each swinging back and forth at about 105 km/s on a **2.61294-day** orbit, exactly twice the TESS
dip period. So each orbit has two eclipses of equal depth (each star passes in front of the other once), plus a smooth
brightness wave because the two stars are stretched into slight egg shapes by each other's pull. The "2.61-day signal"
TTS-0196 saw was the full orbit; the light does not really "go up as much as down". The pair is on no variable-star list
we read, but Gaia DR4's orbit and NASA's full-frame search had both already caught it, so the curiosity is closed as
*already known*. No planet here: the planet verdict from TTS-0196 (nothing at Gaia's 4.928-day period) does not change.

![TESS light folded on the 2.613-day orbit](figures/fold_true_period.png)

## The question
Curiosity C-0009 (`site/content/curiosities.yaml`) came from TTS-0196, a TESS check of Gaia DR4's list of possible
transiting planets (this star is Gaia-TROI-01163, period 4.928 d). TTS-0196 found no dip at Gaia's period, but a very
strong signal at 2.61 days that its search also found in the upside-down copy of the light curve (score 335 right way up,
260 upside down), and guessed a pulsating or spotted star. The question: **is the 2.61-day signal a pulsation or starspots
on a spinning star, and is it on this star?**

## What was done (`scripts/`, `data/`)
DIPLO 0.11.1 (the pinned version) for data loading and the pixel test only; no DIPLO test or cutoff was changed. TESS-SPOC
full-frame light curves through `lccache` and the shared cache: **31 sectors**, 1-13 (2018-19, 30-minute exposures),
27-39 (2020-21, 10-minute) and 61-69 (2023, 200-second); 110,167 good points over 1,880 days (`s02_lightcurve.py` saves them to `data/lc.npz`, left out of the repository at 3 MB; re-run it to rebuild). Run 7 Dec 2026, about
05:38-06:00 UTC (9:38-10:00 PM Pacific on 6 Dec).
1. **Is it already known?** `s01_catalogues.py` (copied from TTS-0221) cone-searched VizieR's Harvard copy (it answered,
   so the Strasbourg copy was not needed) and SIMBAD's Harvard copy. **No row at the star** in VSX (30 arcsec), Gaia DR3
   variability classes, eclipsing binaries, compact companions or variability summary (10 arcsec), ASAS-SN variables,
   ZTF periodic variables, ASAS-SN II, ATLAS variables or the Prsa+2022 TESS eclipsing-binary list (60 arcsec). SIMBAD
   knows it only as TYC 8898-489-1 with survey rows (RAVE, GALAH), no type. `tools/literature.py` (05:44 UTC, 29 of 29
   look-ups answered, `data/literature/`) found 7 papers that point at the star: survey releases (RAVE 4, 5, 6; GALAH
   DR3; a TESS variability-limits table; a PLATO yield table) and the Gaia DR4 transiting-candidate paper that listed it
   as Gaia-TROI-01163. None describes it as a binary. `tools/prefilter.py` (`data/prefilter.csv`) flags it only as the
   Gaia DR4 transit candidate at 4.9278 days.
2. **NASA's lists** (`s05_known.py`, `data/known.json`): not a TOI, CTOI or known planet host, no 2-minute TCE (lists
   fetched 6 Dec 2026, 14:24-17:28 UTC). But **NASA's TESS-SPOC full-frame search (sectors 56-69) logged it**: a
   detection at **1.30648 days**, 115 dips, 28,226 ppm deep, very strong (MES 696), plus a weak second one at the same
   period (MES 8, 403 ppm). It was never made a TOI.
3. **What is it?** `s03_period.py` (`data/period.json`): the strongest period in the whole light curve is **1.30651
   days**, not 2.61; its strong overtones (0.653, 0.435 d) mean a sharp, short dip, not a smooth wave. Fitted sector by
   sector, the period stays between 1.3038 and 1.3084 days and the dip lands at the same place in the cycle (phase 0.92-0.93)
   in all 31 sectors over five years: a clock this steady is an orbit, not spots (spots drift and change). `s04_shape.py`
   (`data/shape.json`): the dip is **V-shaped**, about 2.3 hours long (1.3 hours at half depth), 2.97% at its deepest in
   the fold and 2.57% averaged over the in-dip points (each sector 2.45-2.64%, `figures/fold_true_period.png`). Folded on
   twice the period, the two dips are **equal**: 25,028 +- 116 ppm and 25,235 +- 111 ppm. No extra dip halfway between
   them.
4. **The light between the dips** (`s07_phasecurve.py`, `data/phasecurve.json`): a smooth wave of **1,055 +- 35 ppm**
   with its lowest points at the dips (fitted with the dips masked; error from the sector-to-sector spread). **Control:**
   the same fit at a decoy period (x 1.0137) gives -30 +- 117 ppm, consistent with nothing. That is what two stars
   stretched by each other's pull look like over one 2.61-day orbit: two low points per orbit, both at the eclipses.
5. **Gaia's speed measurements** (`s08_gaia_dr4_rv.py`, `s09_gaia_dr4_orbit.py`, Heidelberg's Gaia DR4 copy answered, so
   ESA's was not needed): Gaia DR4 `nss_two_body_orbit` has a **double-lined (SB2) orbit**: period **2.612936 +- 0.000039
   days**, speed swings 104.3 +- 1.9 and 106.5 +- 2.4 km/s for the two stars (mass ratio 0.98), eccentricity 0.015 +-
   0.017 (round), 22 speed measurements for each star, significance 54.7. Twice the TESS dip period is 2.612999 days,
   0.000063 days (1.6 sigma) from Gaia's. From the speeds, each star weighs at least **1.28 and 1.26 Sun masses**
   (the true masses only if the orbit is seen exactly edge-on): two similar F-type stars. Gaia's DR4 main table already
   takes this star's speed from that orbit (`radial_velocity_origin = nss_two_body_orbit`, `rv_assumed_sb2 = 1`).
6. **Is it on this star?** Gaia's orbit is measured from this star's own spectrum at the same period, so the eclipsing
   pair is this star. The neighbours could not do it anyway: the nearest (21 arcsec, G 16.0) gives about 1% of the light,
   too little to fake a 2.6% dip, and the next ones (46 and 57 arcsec, G 14.1 and 13.8) would need 30%-deep eclipses of
   their own and a matching speed orbit in the target's spectrum. DIPLO's pixel test (`s06_pixels.py`, `data/pixels.json`, cutoffs deep_tests_v14) agrees: in 41 TESS image cut-outs the dimming fits best on the target itself, far better than on any of the 7 other Gaia stars within 1 arcminute (next best, the G 16.0 neighbour, is worse by a chi-squared of 962,158; pass needs over 9), and a planted control dip came back on the target too. The two neighbours bright enough in principle (G 14.1 and 13.8) are both excluded. The dimming centre sits 0.9 arcsec from the target on average (typical error 0.2 arcsec per sector; a TESS pixel is 21 arcsec).
7. `s10_figure.py`: `figures/fold_true_period.png`. `s11_verdicts.py`: verdicts rows (run `2026-12-07_curiosity-C-0009_fb6695`):
   `novelty.known_object` fail (Gaia DR4 SB2 at the same period), `vet.odd_even` information (equal dips: twin stars),
   `stellar.ellipsoidal` information, `pixel.host` pass, `pixel.centroid` and `known.ffi_tce` information, and the verdict row.

## Curiosity follow-up
- **C-0009: already known.** The 2.61-day signal is not a pulsation or starspots. It is the orbit of two near-twin stars
  (Gaia DR4 double-lined spectroscopic binary, 2.61294 days, `data/gaia_dr4_orbit.json`) that eclipse each other twice
  per orbit, 2.6% each, every 1.3065 days (`data/shape.json`), with a 1,055 ppm stretched-star wave in between
  (`data/phasecurve.json`). NASA's full-frame search also logged the dips at 1.30648 days (`data/known.json`). That the
  eclipses are on no variable-star list we read (VSX, Gaia DR3 variability and eclipsing binaries, ASAS-SN, ZTF, ATLAS,
  Prsa+2022) is a gap in those lists, not an unknown pair. Nothing was sent to VSX or anyone outside the project.
- Why TTS-0196 also scored the signal upside down: probably because the upside-down light curve still has a strong
  pattern repeating at the same period (the smooth wave's peaks become dips); this was not measured here.
- Gaia's 4.928-day transit period (Gaia-TROI-01163) matches nothing here (4.928 / 1.3065 = 3.77, not a simple
  fraction); Gaia's own review already marked that candidate REJECTED (TTS-0196 `data/sample.csv`).
- Planet verdict unchanged: no planet signal (TTS-0196); the dips here come from a star.

## Hunch
Hunch: none this run.

## Suggested test improvements
- **Pre-filter does not read Gaia's spectroscopic-binary orbits** (`tools/prefilter.py`; likely). Two curiosity
  follow-ups in a row were settled in one query by a Gaia binary orbit at the eclipse period that no list the pre-filter
  reads contains: TTS-0221 (Gaia DR3 SB1, VizieR I/357) and this run (Gaia DR4 SB2, `gaiadr4.nss_two_body_orbit`). Here
  the pre-filter marked the star "listed" only as a Gaia transit candidate at the wrong period (4.9278 d,
  `data/prefilter.csv`), which said nothing about what the star is. Cost to science: none (the pre-filter only decides
  which stars a hunt skips, and curiosity follow-ups would still check by hand); the last 2 curiosity follow-ups
  were both such pairs. Finding file F-0019.
