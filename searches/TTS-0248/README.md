# TTS-0248: full vetting of TIC 106734003, a Gaia DR4 transit candidate already on a published TESS list

**Result: Unconfirmed signal, not new.** The 8.1434-day dip of TIC 106734003 (Gaia-TROI-01147) is real in the TESS data, but it
fails DIPLO's flatness test and its search score is below the star's own chance level, so it stays an **Unconfirmed signal**. It is
already on the published TESS candidate list T16 (Roth et al. 2026), so it is not a new find; there is no TOI or CTOI for it. Our
independent full vetting adds: a TRICERATOPS false-positive probability (FPP 2.2% as shipped; 1.6% with a hand-widened pixel test, both
above the 1.5% bar for a Strong candidate), a pixel test that points to the target star once a missing bright star is added, and Gaia
DR4 checks that rule out a star but not a brown dwarf (the speeds allow at most about 28 Jupiter masses at 95%).

## The idea in plain words
Gaia, the space telescope that maps the stars, lists about a thousand stars that seem to dim regularly like a planet crossing the
star. This one (a Sun-like G dwarf, 1.17 times the Sun's width, about 534 parsecs = 1,700 light-years away, Gaia brightness 12.9) was
asked for as a full check. The earlier one-star look (TTS-0200, 5 Dec) had already found the dip at Gaia's period and noted it is on
the T16 list. Here the whole of DIPLO 0.14.0 was run on it, in "given period" mode (told the period, 8.1435 d) and in "search" mode
(told nothing), plus the Gaia checks and TRICERATOPS. An outside project (rpinho/planet-hunt) had already looked at this star; we did
not contact it, and nothing here goes outside the project.

## What was done (`scripts/`, `data/`)
1. **DIPLO 0.14.0**, config `quick@12`, given and search modes (`data/diplo_given/`, `data/diplo_search/`; DIPLO's own provenance files there are named diplo_run_provenance.json). NASA has no light curve
   for this star (no 2-minute or full-frame SPOC curve), so DIPLO built one from the TESS images (7 sectors: 9, 10, 36, 63, 90, 99,
   100; `pixel_lightcurve_v1`). Both modes give the same lead signal; search mode also lists 2 weaker signals, both below chance level.
2. **Deep tests** (`scripts/s01_deep.py` -> `data/deep_pixel_lc.json`). DIPLO's command line stops after the quick tests when one fails,
   so the deep tests were run on the same signal by hand through DIPLO's own function (information, never a pass).
3. **Gaia DR4** (`scripts/s02_gaia_dr4.py`, ESA TAP; the Heidelberg copy was the fallback and was not needed): star row, orbit and
   acceleration tables, brightness neighbours. **Gaia's own radial speeds** (`s03_rv_limit.py`, ESA bulk files) and **position
   measurements** (`s06_wobble_limit.py`, epoch astrometry), with the rule written in each script before the fit.
4. **Pixel test by hand** (`s04_pixels_hand.py`): DIPLO's own code, scene radius widened from 160 to 230 arcsec, nothing else changed.
5. **TRICERATOPS** in GitHub Actions (run 47965782241; the workflow and script kept the name `tts0245` from before this number was reassigned: `ops/tts0245-triceratops/`), 20 repeats per variant on 4 machines, as shipped
   (`frozen`) and with the hand-widened pixel scene (`hand230`) (`data/triceratops/`).
6. **Depth comparison** (`s07_depth_compare.py`), **literature look-up** (`data/literature/`), **verdicts rows** (`s08_verdicts.py`).

## What we found
| Test | Result | File |
| --- | --- | --- |
| Dip (given mode) | 8.14344 d, 3.87 h, depth 7,101 ppm (0.71%) in DIPLO's box fit; 21 dips; signal-to-noise 48 | `data/diplo_given/results.json` |
| Odd vs even | 0.7 sigma (alike); no secondary eclipse (-0.38 sigma) | same |
| Seen every season | 5 seasons, 20-30 each | same |
| Held-out half of the data | seen again, 30 sigma over 12 predicted dips (recorded only) | `data/deep_pixel_lc.json` |
| Flat outside the dips | **fails: 5.4 vs 3** (red-noise version 3.6, also above 3) | same |
| Search score vs chance level | **13.3 vs 14.9: below chance level**, so a tier above Unconfirmed signal is not allowed | same |
| Star density, shape, LEO-Vetter | density fits (fit 0.60, star 0.77 solar); a large body ruled out; LEO passes | same |
| Pixel host, as shipped | **not measured** (see below) | same |
| Pixel host, hand variant (scene 230") | target is the best host in 7 sectors; every neighbour excluded; centroid offset 3.7" (single-sector error 3.5") | `data/pixels_hand_scene230.json` |
| TRICERATOPS, as shipped | **FPP 2.2%** (range 0.8-4.2% over 20 runs), NFPP 5e-19; assumes the dip is real and a typical target | `data/triceratops/tri_frozen.json` |
| TRICERATOPS, hand pixel scene | **FPP 1.6%** (range 0.2-3.7%), NFPP 0; 3 neighbours left out (all neighbours in: 1.9%) | `data/triceratops/tri_hand230.json` |
| Gaia RUWE, orbit, acceleration | RUWE 0.98; no orbit and no acceleration solution (silence is not a pass) | `data/gaia_*.csv` |
| Gaia radial speeds at the dip period | 91 valid epochs, swing 1.3 km/s (95% upper 2.6), companion at most 28 Jupiter masses (95%): not a star; 33% of shuffled copies swing as much, so no swing is detected | `data/rv_limit.json` |
| Gaia position wobble at the dip period | 154 passes, amplitude below 0.025 mas (95%): companion below about 205 Jupiter masses; weighs nothing useful | `data/wobble_limit.json` |
| Neighbours | nearest G < 16.6 star 28.6" away (3.7 mag fainter); a G 9.6 star 164" away is the one the pixel test missed | `data/gaia_neighbours.csv` |
| Other lists | T16 (P 8.1423 d): known. No TOI/CTOI; no TESS-SPOC full-frame report; not in VSX. ADS full text finds no paper naming the star (**not proof it is unstudied**) | `data/literature/` |

**Why the pixel test was not measured.** A G 9.6 star sits just outside DIPLO's 160 arcsec scene, in the corner of the 15x15 pixel
cutout. Without it the scene fit slides to its limit in every sector and every sector is dropped. This is recorded as F-0021
(one star, so seen once). The hand variant changes only the scene radius; it is labelled as a hand check and cannot pass the star.

**Depth.** TTS-0200 quoted 3,982 ppm from a flattened QLP curve, and the outside project 5,750 ppm. With the same local-baseline
method on unflattened curves (`data/depth_compare.json`) QLP gives 6,250 ppm (95% range 5,720-7,250, 16 dips) and DIPLO's
image-built curve 7,210 ppm (6,530-7,710, 18 dips): the ranges overlap, and a 0.65-0.72% dip on a 1.17 solar-width star is about
0.9 Jupiter widths. The earlier lower figure is consistent with detrending eating part of a 3.9-hour dip. Different depths between
methods (3,980 to 7,210 ppm) are quoted together, not averaged.

## Tier and what it adds
**Unconfirmed signal (known-list candidate).** The pessimism rule ("when in doubt, downgrade") decides: the frozen quick tests fail
flatness, the search score is below chance level, and TRICERATOPS is above 1.5% both ways. Every other deep test passes or is information only (pixel test: hand variant only). Things that
would move it: a radial-velocity orbit (the Gaia speeds allow up to about 28 Jupiter masses) or a ground-based dip check.
The dip ephemeris is in `data/given_signal.json` (P 8.14344 d, t0 BTJD 1551.876).

## Suggested test improvements
- **Pixel test scene** (F-0021): a bright star just outside the 160 arcsec scene made the pixel test unmeasurable in all 7 sectors.
  One star so far; not a fix thread yet.
- **Flatness**: this star fails flatness while its other tests pass. One star; no change proposed.

## Not done / limits
No Gaia DR4 "weighs" row exists in DIPLO yet (idea file, diplo docs/ideas/gaia-weighs-candidates.md); the two Gaia mass limits here
are hand fits. The Gaia speeds are coarse (error 4.5 km/s per epoch), so a 13-28 Jupiter-mass brown dwarf is not excluded.
