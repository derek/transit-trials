# TTS-0214: follow-up of curiosity C-0005, the 4.5-hour light swing on TIC 92025383

**Result: explained. TIC 92025383 (Gaia-TROI-01045) is not a pulsating star: it holds an eclipsing pair of stars with a
0.37346-day (about 9-hour) orbit, twice the 4.5-hour swing seen earlier, and the eclipses come from the target's own
position in TESS's images (within about 3 arcseconds).** The two eclipses per orbit are 1.1% and 0.86% deep, with flat
bright stretches between them, which points to two similar stars fainter than the Sun-like star whose light they are mixed
with. It is on none of the variable-star or eclipsing-pair lists we checked (unlisted); SIMBAD could not be checked. Not a
planet signal, and this changes no planet verdict.

## The question
Curiosity C-0005 (`site/content/curiosities.yaml`) came from TTS-0191: Gaia listed a possible transit on this star every
0.611 days, but TESS showed no dip there and instead a light swing of about 0.6% every 0.187 days (4.5 hours). The question
was: **is this a fast pulsating star or a contact pair of stars, and is the swing on this star or on a neighbour?**
The star is Gaia DR3 3935640543786786176, G 12.65, a Sun-like star (about 6,060 K, 1.11 Sun radii, `searches/TTS-0191/data/sample.csv`).

## What was done (`scripts/`, `data/`)
DIPLO 0.8.0 (the pinned version) for data loading only; no DIPLO test or cutoff was used or changed.
1. **Is it already known?** Cone searches of 120 arcsec on VizieR's Harvard copy (`data/catalogues.json`): VSX, the Gaia DR3
   variability classes, Gaia DR3 eclipsing binaries, Gaia DR3 compact companions, the ZTF periodic-variable list (Chen+2020),
   the ASAS-SN variable-star list and the TESS eclipsing-binary list (Prsa+2022). **None lists the star**, and Gaia DR3 does
   not flag it as variable. **SIMBAD is unmeasured**: the Harvard copy did not reply and both Strasbourg copies returned a
   "Page unavailable" page.
2. **What is it?** TESS-SPOC full-frame light curves from sectors 23 (30-minute images) and 49 (10-minute images), not
   flattened (`scripts/s01_lc.py` -> `data/lc_analysis.json`; `scripts/s02_fold.py` -> `data/fold_by_sector.json`,
   `data/fold_2P.png`).
   - Frequency analysis with repeated subtraction: the strongest peak is at 0.18668 days, and the next four are exactly 2,
     3, 4 and 5 times its frequency, plus a weak peak at half its frequency (0.37345 days). **No peak that is not one of
     these harmonics**, which a pulsating star of this kind usually shows. (Sector 23's 30-minute sampling folds the same
     peaks to other frequencies; its 0.37344-day fold agrees.)
   - Folded at 0.37346 days there are **two dips per orbit half a cycle apart, of different depth**: 10,950 and 8,590 ppm in
     sector 49 (difference 5.1 sigma), 9,540 and 7,890 ppm in sector 23 (1.1 sigma; coarser images). Each dip lasts about
     0.12 of the cycle (about 65 minutes), and the star sits near full brightness for 60-75% of the cycle. That is the shape
     of an eclipsing pair, not of a pulsation and not of a contact pair (whose light changes all the time).
3. **Is it on this star?** TESS cut-out images of both sectors, 15x15 pixels (`scripts/s03_pixels.py` -> `data/pixels.json`,
   `data/diffimage_s*.npy`): each pixel's light during the eclipses minus between them, after removing slow changes. The
   dimming is strongest on the target's own pixel (48 sigma in sector 49, 26 sigma in sector 23), and its centre lies 0.16
   pixel (about 3 arcsec) from the target's Gaia position in both sectors. The only bright neighbour, a G 9.0 star 131 arcsec
   away (a long-period variable, VSX ASAS J124521+1731.3, 37.6 days), shows no dimming. No Gaia star brighter than G 18.8
   lies within 60 arcsec, and none of those faint ones could make a 1% dip.
4. One verdicts row per test (`scripts/s04_verdicts.py`): vet.secondary fail (unequal dips), pixel.host pass, verdict fail.

## Curiosity follow-up
- **C-0005: explained.** An eclipsing pair with a 0.37346-day orbit, on the target's position to within about 3 arcsec,
  unlisted on every list checked (VizieR Harvard copy; SIMBAD unmeasured). The 4.5-hour swing is half the orbit.
- Why the pair is probably not the Sun-like star itself: two stars like it in a 0.373-day orbit would be about 2.8 Sun radii
  apart and would touch, giving a large, ever-changing light curve rather than flat tops with 1% dips. Two nearly equal dips
  mean two similar stars. The simplest fit is a fainter pair of similar stars whose light is mixed with the brighter star's,
  either bound to it or by chance in the same direction. TESS's 21-arcsec pixels cannot tell these apart; this part is a
  reasoned guess, not a measurement.

## Hunch
A hunch, not a finding: Gaia's own transit list (13 low points, 6.3 mmag deep, 32 minutes, `searches/TTS-0191/data/sample.csv`)
probably caught these same eclipses and paired them with a wrong period (0.6108 days), since the depth and length are close
to TESS's eclipses. Folding Gaia DR4's own brightness measurements at 0.37346 days would test it; if Gaia's low points line
up with the eclipses, the pair is also within Gaia's much sharper view of the target.

## Suggested test improvements
none.

## Sources and files
`data/catalogues.json` (lists and which copy answered), `data/lc_analysis.json`, `data/fold_by_sector.json`,
`data/fold_2P.png`, `data/pixels.json`, `provenance.json`. Write-up by hand: the Platform credit was at its usage limit.
