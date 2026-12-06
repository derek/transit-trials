# TTS-0217: follow-up of curiosity C-0007, eclipses plus a wave on TIC 110107016

**Result: explained, two different stars.** The eclipses every 7.0608 days come from the target, TIC 110107016
(Gaia DR3 5614869299362677632, G 12.5), but the 1.69-day wave does not: it is light from a brighter neighbour 109
arcseconds away, TIC 110106902 (G 11.6), which ASAS-SN, Gaia DR3, VSX and SIMBAD already list as an eclipsing pair with
a 1.6946-day period. So the target is not a pulsating star. One side effect matters for the planet record: once the
neighbour's light is removed, the target's two dips per 7.06-day cycle have **equal depths within 1.6 sigma**, so the
"unequal dips" reason TTS-0194 gave for ruling the signal out came from the neighbour. The signal stays **not a planet
candidate** on other evidence (Gaia's speed measurements of the star swing by about 200 km/s, and the dips need a body
about 1.6-1.9 times Jupiter's size), and a fresh check is queued as hunch lead H-0217. Since the 6 Dec pre-filter, we
also know the signal is already on another team's published list (T16, Roth et al. 2026) as a transit candidate at
3.5308 days.

## The question
Curiosity C-0007 (`site/content/curiosities.yaml`) came from TTS-0194, a TESS check of Gaia's list of possible transiting
planets. TIC 110107016 dipped at twice Gaia's period with two unequal dips, plus a strong 1.69-day wave that showed up in
both the real and the upside-down light curve. About half the light in its TESS pixels comes from other stars (TIC
contamination ratio 0.49). The question: **is this a pulsating star in an eclipsing pair, or are the eclipses and the wave
on two different stars?**

## What was done (`scripts/`, `data/`)
DIPLO 0.9.0 (the pinned version) for data loading only; no DIPLO test or cutoff was used or changed. Light curves: QLP
sectors 7, 34, 61 and 88 (2019-2025, 30-minute to 200-second exposures) and TESScut 15x15 pixel cutouts of sectors 61 and
88, all from MAST through the shared cache.
1. `s01_lc.py`, `s02_wave.py`: with the eclipses masked, the strongest rhythm is 0.42365 d in every sector (0.4236-0.4239
   d), with more at 0.566, 0.338 and 0.283 d. All of them are whole-number multiples of one 1.6946-day cycle: fitting that
   cycle, its 3rd to 6th multiples carry 780-1,290 ppm each (bootstrap errors 50-85 ppm), while the 1st and 2nd are at the
   noise level (23 and 80 ppm; chance level 75 and 126 ppm). So the "wave" repeats every 1.6946 days, the 1.69 days that
   TTS-0194 saw. A single pulsation would not repeat this exact pattern.
2. `s03_pixels.py`, `s07_figure.py` (`data/pixel_maps.png`): each TESS pixel was fitted at the same time with the eclipse
   shape and the wave shape (taken from the QLP curve), after removing slow changes and the per-cadence background left
   in the cutout (a first try without that left a uniform offset over the whole map). The **eclipses** peak on the
   target's own pixel in both sectors (28 sigma), centred 0.03 and 0.01 pixel (under 1 arcsecond) from the target's
   Gaia position. The **wave** peaks about 5 pixels away (85-87 sigma), centred 0.1-0.3 pixel from TIC 110106902, and is
   absent on the target's pixel (0.6 and -2.8 sigma).
3. `s04_catalogues.py` (VizieR Harvard copy and SIMBAD Harvard copy both answered, 6 Dec 2026 21:44 UTC):
   - **Neighbour TIC 110106902** (Gaia DR3 5614868921409417984): ASAS-SN variable J073517.83-254524.9, type EA (eclipsing
     pair), period 1.6946 d, 0.43 mag deep; Gaia DR3 eclipsing-binary table, frequency 0.590112 per day (period 1.69459 d);
     Gaia DR3 class ECL; VSX GDS J0735178-254525; SIMBAD "EB*" (ATO J113.8242-25.7572). Already known.
   - **Target TIC 110107016**: no row in VSX (30 arcsec), the Gaia DR3 variability summary, classes, eclipsing binaries
     or compact companions, ASAS-SN, ZTF (Chen+2020) or the TESS eclipsing-binary list (Prsa+2022) within 10-60 arcsec;
     SIMBAD has no object within 30 arcsec. The pre-filter (`tools/prefilter.py`, `data/prefilter.csv`) finds it on
     **T16 (Roth et al. 2026) as a transit candidate at 3.5308 d** and on the Gaia DR4 transit-candidate list at 3.5305 d.
     So as an eclipsing pair it is unlisted, but its dip is already on a published candidate list.
4. `s05_eclipses.py`, `s06_odd_even.py`: the two dips half a cycle apart, measured the same way as TTS-0194 (0.076-day
   window): **7,370 vs 5,100 ppm (5.1 sigma) on the curve as it is, but 6,830 +- 280 vs 6,160 +- 320 ppm (1.6 sigma)
   after the neighbour's 1.6946-day light is fitted out.** Per sector (after the same removal) both dips stay at
   5,400-9,100 ppm with errors of 520-880 ppm, and the primary minimum lands within 6-19 minutes of one fixed 7.0608-day
   schedule in all four sectors from 2019 to 2025: the period holds steady.
5. `s08_verdicts.py`: verdicts rows (run `2026-12-06_curiosity-C-0007_19e969`): `pixel.host` pass (eclipses on the target),
   `vet.odd_even` pass at 1.6 sigma on the 3.5304-d signal with the neighbour removed, `gaia.rv_scatter` information, `gaia.eb_neighbour`
   fail for the wave, and the verdict row.

## Curiosity follow-up
- **C-0007: explained.** Two different stars: the eclipses are on TIC 110107016, the 1.69-day wave is the known eclipsing
  pair TIC 110106902, 109 arcsec away, whose light leaks into the target's light curve (`data/pixels.json`,
  `data/catalogues_neighbour.json`). The target is not shown to pulsate.
- **What the target's dips are is less settled than TTS-0194 said.** With the neighbour removed the dips are equal within
  1.6 sigma (`data/odd_even.json`), so they may be one dip every 3.5304 days (Gaia's and T16's period) rather than two
  different eclipses every 7.06 days. Two things still say "pair of stars", not planet: Gaia DR3's speed measurements of
  the star swing by 209.6 km/s across 24 visits (a planet moves its star by under 1 km/s), though 12 of those 24 were
  untangled from neighbours in this crowded field; and the dips, about 0.65% deep, need a body about 1.6 Jupiter radii
  across on a star of 2.0 Sun radii, or about 1.9 if half the light is from other stars. The planet verdict stays: not a
  candidate. A 4.9-arcsec neighbour (G 16.9) sits inside the target's pixel and cannot be separated by this test.

## Hunch
A hunch, not a finding: TTS-0194's "unequal dips" verdict on this star was made by its neighbour, and the same leak may
have fooled the odd/even check on other stars in crowded fields. On this star the difference fell from 5.1 to 1.6 sigma once
the neighbour's 1.6946-day light was fitted out (`data/odd_even.json`). Test (H-0217): rebuild TIC 110107016's light curve
from its own pixel with `tools/hunt_kit.py tesscut` (the neighbour sits 5 pixels away) and run DIPLO's `triage_star` and
`deep_periodic` at 3.5304 d, labelled as a check of a known T16 candidate.

## Suggested test improvements
- **Odd/even test with a variable neighbour (hunch).** Weakness: a known eclipsing pair 109 arcsec away put a 1.6946-day
  pattern into the target's QLP light curve, and the odd/even check read it as unequal dips (5.1 sigma as is, 1.6 sigma
  with the neighbour removed; one star, `data/odd_even.json`). Cost of the obvious fix (fitting out a listed neighbour's
  known period before odd/even): not measured; it would also weaken the test on true pairs whose neighbour happens to
  vary. One star, so a hunch only.

## Sources and files
`data/catalogues_target.json`, `data/catalogues_neighbour.json` (lists, radius and which copy answered),
`data/gaia_neighbours_raw.tsv`, `data/lc_analysis.json`, `data/wave.json`, `data/wave_fold.png`, `data/pixels.json`,
`data/pixel_maps.png`, `data/eclipses_by_sector.json`, `data/odd_even.json`, `data/prefilter*.csv`,
`data/prefilter_sources.json`, `provenance.json`. The light curve `data/lc.npy` and the pixel maps `data/*_map_s*.npy` are
not committed; `scripts/s01_lc.py` and `scripts/s03_pixels.py` rebuild them from the shared cache. Write-up by hand: the
Platform credit was at its usage limit on 6 Dec 2026.
