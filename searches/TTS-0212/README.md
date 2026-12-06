# TTS-0212: follow-up of curiosity C-0006, the big daily light wave on TIC 194923900

**Result: explained. TIC 194923900 (Gaia DR3 4050000537741625472) behaves like an ordinary pair of stars orbiting so close
that they touch (a contact pair), with a 1.017-day orbit, the same period Gaia gives.** Its light changes all the time by
15-18% from top to bottom, with two low points per orbit that differ: one is deeper and pointed, the other shallower and
flat-bottomed, in all three TESS sectors (2019 and 2025). The changing light comes from the target's own position in TESS's
images. It is on none of the variable-star lists we checked (unlisted); SIMBAD could not be checked. Not a planet signal,
and this changes no planet verdict. Hunch lead H-0193, which asked the same question, **held up**.

## The question
Curiosity C-0006 (`site/content/curiosities.yaml`) came from TTS-0193, a look at the brightest stars on Gaia's list of
stars with a possible dark heavy partner. This one (G 12.2, about 7,500 K, 3.1 Sun radii in Gaia's estimate,
`searches/TTS-0193/data/sample.csv`) showed a large wave (about 7%) and would overfill the space its partner's pull allows.
The question: **is it an ordinary contact pair of stars that no list has yet?** Hunch H-0193 asked the same, with this test:
look it up in the Gaia DR3 eclipsing-binary table and the ASAS-SN and ZTF variable catalogues, and fold its TESS data at
twice Gaia's period for unequal low points. Written beforehand: *held up if a listed eclipsing class or two unequal minima
appear at 1.017 or 2.034 d.*

## What was done (`scripts/`, `data/`)
DIPLO 0.8.0 (the pinned version) for data loading only; no DIPLO test or cutoff was used or changed. The light curves are
QLP full-frame light curves (sector 13 at 30-minute and sectors 91 and 92 at 200-second steps; no TESS-SPOC file exists),
loaded with the TTS-0193 loader (`scripts/qlp_load.py`).
1. **Is it already known?** Cone searches on VizieR's Harvard copy (`scripts/s04_catalogues.py` -> `data/catalogues.json`):
   VSX (60 arcsec), the Gaia DR3 variability summary, variability classes, eclipsing binaries and compact companions
   (10 arcsec), the ASAS-SN variable-star list, the ZTF periodic-variable list (Chen+2020) and the TESS eclipsing-binary
   list (Prsa+2022) (60 arcsec). **None lists the star**, and Gaia DR3 does not flag it as variable. The nearest VSX entries
   are other stars: OGLE-BLG-ECL-300861 (26 arcsec, 0.7096 d, I 17.0) and OGLE-BLG-ECL-300379 (36 arcsec, 0.2906 d). The star
   is far too bright for OGLE's bulge survey, which may be why it is missing there. The ZTF list has no star within 30 arcmin
   (this far south is at ZTF's edge), so ZTF is effectively *not measured* here. **SIMBAD is unmeasured**: the Harvard copy
   did not reply and both Strasbourg copies returned HTTP 404.
2. **What is it?** (`scripts/s01_lc.py` -> `data/lc_analysis.json`; `scripts/s02_fold.py` -> `data/fold_by_sector.json`,
   `data/fold.png`; `scripts/s03_harmonics.py` -> `data/harmonics.json`)
   - The strongest rhythm in every sector is 0.5085 days, exactly half of Gaia's period, as expected for a contact pair
     (two low points per orbit). The orbit, refined per sector, is 1.0173, 1.0169 and 1.0170 days.
   - Folded at 1.017 days the light never stops changing: 14.6%, 14.6% and 17.6% from top to bottom in sectors 13, 91 and 92.
   - **The two low points differ, in all three sectors.** A shape fit with six rhythms at the orbit's multiples shows a third
     multiple, which only appears when the two halves of the orbit differ, of 10,489, 11,899 and 9,202 ppm, that is 7.4, 5.5
     and 6.5 times its uncertainty (uncertainties from re-sampling whole orbits, 19-22 per sector). Measured at fixed phases,
     the deeper low point is 1.4-1.8% deeper than the other (2.2-3.2 sigma per sector) and pointed, while the shallower one
     is flat-bottomed (its centre-to-shoulder drop is 1.1-1.8% against 2.9-3.4% for the deeper one). A flat-bottomed low
     point is what a total eclipse looks like, when one star passes fully in front of the other.
   - Folded at 2.034 days (twice the orbit), the four low points repeat in pairs; nothing new appears at the longer period.
3. **Is it on this star?** TESS cut-out images of sectors 91 and 92, 15x15 pixels (`scripts/s05_pixels.py` ->
   `data/pixels.json`, `data/ampmap_s*.npy`): each pixel's light was fitted with the light curve's shape, giving a map of
   where the changing light is. The map peaks on the target's own pixel (126 and 270 sigma), and its centre lies 0.09 and
   0.12 pixel (about 2 arcsec) from the target's Gaia position. The nearest star brighter than G 16 (G 14.5, 13.6 arcsec
   away, `data/gaia_neighbours_G16_150as.tsv`) is 0.6 pixel from that centre; it is 2.3 magnitudes fainter than the target
   and could not make a 15% change in the combined light. The Gaia stars within 6 arcsec are G 18.5-19.9, too faint as well.
4. One verdicts row per test (`scripts/s06_verdicts.py`): vet.secondary fail (unequal low points), pixel.host pass,
   verdict fail.

## Curiosity follow-up
- **C-0006: explained.** A contact-type eclipsing pair with a 1.0170-day orbit, on the target to within about 2 arcsec,
  unlisted on every list checked (VizieR Harvard copy; SIMBAD unmeasured, ZTF effectively not covering this sky).
- A rough size check, not a measurement: two stars of about 1.5 Sun masses each in a 1.017-day orbit are about 6.1 Sun radii
  apart, and each can fill about 2.3 Sun radii before touching the other. Gaia's 3.1 Sun radii treats the pair's combined
  light as one star; two equal stars giving the same light would be about 2.2 Sun radii each, so just touching. That fits a
  contact pair.

## Hunch follow-up
- **H-0193** (from TTS-0193): **held up.** Its HELD UP IF line asked for a listed eclipsing class *or* two unequal minima at
  1.017 or 2.034 d. No list has it, but two unequal low points appear at 1.017 d in all three sectors (third-multiple
  rhythm 5.5-7.4 sigma per sector, `data/harmonics.json`). "Held up" means only that the ordinary explanation fits: it is a
  contact pair, not a dark heavy partner.

## Hunch
A hunch, not a finding: Gaia's "possible dark heavy partner" label for this star probably comes from treating a pair of two
similar, both shining stars as one star with an unseen companion; with two equal stars, the light centre barely moves while
the mass is large. TTS-0193 found 6 of its 7 brightest such stars already listed as ordinary variables, and this seventh is
one too. Test: for the other stars on that Gaia list with periods under 2 days, count how many show a contact-pair light curve
in TESS (the same fold and third-multiple check as `scripts/s03_harmonics.py`); held up if more than half do.

## Suggested test improvements
none.

## Sources and files
`data/catalogues.json` (lists, radius and which copy answered), `data/lc_analysis.json`, `data/fold_by_sector.json`,
`data/fold.png`, `data/harmonics.json`, `data/pixels.json`, `provenance.json`. The light curve `data/lc.npy` is not
committed; `scripts/s01_lc.py` rebuilds it from the shared cache. Write-up by hand: the Platform credit was at its usage limit
on 6 Dec 2026.
