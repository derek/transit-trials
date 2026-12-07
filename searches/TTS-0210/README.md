# TTS-0210: Oasis (TIC 331695337): which star makes the dip, and how deep is it really?

**Result: the dip is on Oasis itself, but it is about 1% deep, not 0.16%, so the body is giant-sized (about 18 to 22
Earth radii, 1.6 to 2 times Jupiter's width). It passes DIPLO's frozen giant-planet gates and the density and
LEO-Vetter tests, but the shape test and DIPLO's own pixel test are not measured, and it could just as well be a small
star. Tier: Unconfirmed signal (case [TTC-0044](../../cases/TTC-0044/case.yaml)). It is also not unlisted: Gaia DR4
already lists it as a transit candidate (Gaia-TROI-00902).** TRICERATOPS: see "TRICERATOPS" below.

## The idea in plain words
TTS-0207 found a 1.786-day dip of about 0.16% on Oasis (TIC 331695337), a faint F-type star (Gaia G 14.32), using a
3x3-pixel box on TESS full-frame cutouts. TESS pixels are 21 arcseconds wide, and two brighter stars sit next to Oasis:
Gaia G 12.71 at 23 arcsec and G 12.97 at 32 arcsec (`data/gaia_field.csv`). Two questions decide what the dip is:
1. **Which star dims?** If it is a neighbour, Oasis has no signal at all.
2. **How deep is the dip on that star?** The neighbours' light waters it down in the box; the real depth sets the size.

## What was done (`scripts/`, `data/`, `logs/`)
DIPLO 0.8.0 (the pinned version) and its frozen cutoffs, unchanged. Nothing was tuned to this star.
1. `s01_gaia_field.py`: Gaia DR3 stars within 2.5 arcmin (ESA Gaia TAP answered; Heidelberg is the second copy).
2. `s02_pixels.py`: TESScut 15x15-pixel cutouts for sectors 14, 15, 41, 55 and 82 (MAST TESScut through the shared
   cache), local background removed per frame, every pixel flattened with a running median that leaves the dips out,
   then a **difference image** per sector: average brightness just outside the dips minus inside them (where light goes
   missing). Picture: `data/diff_images.png`.
3. `s04_locate.py`: the cutout is lined up with Gaia by fitting the out-of-dip image with one round blur per Gaia star
   (relative brightness fixed from Gaia), then the difference image is fitted with one blur at a free position, and with
   the blur fixed on each nearby star in turn (`data/locate.json`). The image fit also gives Oasis's share of the light
   in the 3x3 box.
4. `s05_giant_gates.py`: TTS-0207's own light curve with each sector's neighbour light taken out (flux minus
   (1 - Oasis's share) x the sector's median, share measured in step 3), then DIPLO's search exactly as TTS-0207 (real
   and upside down) and DIPLO's frozen gates: `giant_gates_v2` (the list DIPLO uses for 8-22.4 Earth radii) and, for the
   record, `periodic_gates_v10` (`data/gates_neighbours_removed.json`).
5. `s06_deep.py`: DIPLO `deep_periodic` with the frozen `deep_tests_v10` on that light curve (`data/deep_neighbours_removed.jsonl`);
   the same with TRICERATOPS in GitHub Actions (not measured: see "TRICERATOPS" below).
6. `../../tools/prefilter.py` (`data/prefilter.csv`) and the literature look-up (`cases/TTC-0044/literature/`).
7. `s07_numbers.py`: headline numbers (`data/numbers.json`) and the folded light curve (`data/fold_neighbours_removed.png`).

## What we found
**The dip is on Oasis** (`data/locate.json`, `data/numbers.json` per_sector). In every sector the missing light sits
1 to 10 arcsec from Oasis (a twentieth to a half of a pixel), and a blur on Oasis fits the difference image better
than a blur on any other star:

| Sector | Missing light, distance from Oasis | Oasis's share of the 3x3 box | Dip on Oasis | Next-best star (worse fit, chi-square) | Bright neighbours (worse fit) |
| --- | --- | --- | --- | --- | --- |
| 14 | 7 arcsec | 15% | 1.28% | G 16.86 at 37 arcsec (+43) | G 12.97: +43 |
| 15 | 10 arcsec | 16% | 1.06% | G 17.25 at 24 arcsec (+29) | G 12.97: +55, G 12.71: +68 |
| 41 | 1 arcsec | 16% | 1.30% | G 17.25 at 23 arcsec (+214) | G 12.71: +232, G 12.97: +282 |
| 55 | 5 arcsec | 16% | 1.24% | G 17.25 at 21 arcsec (+252) | G 12.97: +289, G 12.71: +350 |
| 82 | 4 arcsec | 16% | 1.09% | G 17.58 at 23 arcsec (+284) | G 12.71: +305, G 12.97: +323 |

A difference of 9 in chi-square is the usual bar for "clearly worse"; every other star is worse by 29 or more in every
sector. A fainter star would need a dip of 7 to 15% to make this signal, and would sit visibly off Oasis.

**The real depth is about 1%, so the body is giant-sized.** Oasis gives only about 16% of the light in the box (the
two neighbours most of the rest), so TTS-0207's 0.16% dip is about 1% on Oasis. DIPLO on the neighbours-removed
light curve: depth 0.98 +- 0.04%, 53 dips, search score (SDE) 27.4 against 10.0 for the best upside-down peak, odd and
even dips 0.95% and 1.01% (0.4 sigma apart), duration 2.9 h. DIPLO's size estimate is 18.0 Earth radii, so its small-planet
list fails it on size (under 8) and its giant list applies. **All `giant_gates_v2` gates pass**; the upside-down peaks
all fail. The pixel fits give 1.06-1.30% per sector, and **Gaia, which sees Oasis apart from its neighbours, lists
14,567 ppm (1.46%)** at the same period (15.823 mmag; `ops/astrobot/dr4_scout`). With TIC's star radius (1.66 Suns) that
is 18 to 22 Earth radii: near the top of the giant gate's 8-22.4 range, and the size of an inflated hot Jupiter or of a
small red-dwarf star.

**DIPLO deep tests** (`deep_tests_v10`, `logs/s06.log`): star density **pass** (the dip's shape agrees with the
star's density, b = 0.40); LEO-Vetter **pass**; hold-out seen again in both halves (recorded only); Gaia flags none
(RUWE 1.03, no orbit or eclipse listed); **shape test not measured** (too noisy to rule out a large body); **DIPLO's
pixel test not measured** (it again failed to line up the cutouts with Gaia in all 5 sectors; our own difference images
above stand in for it, but they are not DIPLO's frozen test). DIPLO's overall answer: not measured.

**Second dip:** at half a cycle the light curve is 0.107 +- 0.044% lower (2.4 sigma, below DIPLO's 3-sigma bar). A
small star behind Oasis would show a dip of roughly this size; a hot giant planet one somewhat smaller. Not decisive.

**Not unlisted.** The prefilter (`data/prefilter.csv`) puts Oasis on Gaia DR4's transit-candidate list
(`vari_planetary_transit`, Gaia-TROI-00902, P = 1.7864 d): this is how TTS-0207 picked it. It is on no TOI, CTOI, NASA,
TESS EB or VSX list and has no NASA full-frame detection report (DIPLO `known.ffi_tce`, MAST, 6 Dec). SIMBAD did not
answer on either copy (Strasbourg HTTP 404, Harvard 504), so its SIMBAD check is not measured.

**Gaia radial velocity:** Gaia DR3 (VizieR Harvard copy; ESA and Heidelberg TAP were down) gives 15.3 +- 6.4 km/s from
22 visits, with no amplitude published for a star this faint. A small star (0.15-0.2 Suns) in a 1.8-day orbit would swing Oasis
by about 23-31 km/s, a giant planet by under 1 km/s; Gaia DR3's numbers cannot tell. Not measured.

## TRICERATOPS
**Not measured** (never a pass). It was run in GitHub Actions, because a thread's cloud machine cannot hold it, and four tries
gave no score:
- run 47679577961 stopped at once (the neighbours-removed light curve was not in the checkout);
- runs 47680335280 and 47681804830 lost their runner (exit 143) just as TRICERATOPS started four runs side by side, the
  second even with 24 GB of extra swap;
- run 47688111866 ran one TRICERATOPS run at a time (`DIPLO_TRICERATOPS_WORKERS=1`). Memory stayed at 5-7 GB of 16, but
  TRICERATOPS had not finished after about 5 h 45 min, so the job hit its time limit (6 Dec, 10:55 AM to 4:45 PM PT).
  The deep tests before it finished in about 5 minutes; their output matches `data/deep_neighbours_removed.jsonl`.
The field is crowded (every Gaia star within 2.5 arcmin is a scenario TRICERATOPS has to compute), which is the most
likely reason for the long run; this was not checked further. The tier does not depend on it: at 18-22 Earth radii a
small star and an inflated giant planet look the same to TRICERATOPS too, and only radial velocities can tell them apart.

## Tier
**Unconfirmed signal.** The dip is real, periodic and on Oasis, and passes every giant-planet gate that DIPLO applies, but
(1) two kill tests are not measured (shape, DIPLO's pixel test), (2) at 18-22 Earth radii a small star is as likely as an
inflated giant planet, and only radial velocities (the star's to-and-fro speed) can tell them apart, and (3) when in
doubt, downgrade. It is also Gaia's candidate before it is ours.

## Suggested test improvements
- **DIPLO's pixel test on crowded TESScut stars (seen twice: TTS-0207 and here).** `pixels.run` fails to line up the
  cutouts with Gaia in all 5 sectors (`sectors_bad_registration`), while a simple fit of the out-of-dip image with Gaia
  stars (s04) lines them up to within 0.1-0.5 pixel. Fix: fall back to fitting a whole-image shift when its own alignment
  fails. Changes no verdict, turns "not measured" into a measurement. Sureness: likely (2 runs, same star).
- **Dilution on our own cutout light curves (seen 3 times: TTS-0207, TTS-0208 TIC 332506555, here).** Our TESScut
  photometry is not corrected for neighbours, so a giant-sized dip can look small and take the small-planet route. The
  "light curves from TESS images" work in DIPLO (pixel_lightcurve_v1) already removes neighbours' light by Gaia share;
  until then hunts should compare the TESS depth with Gaia's (here 1.46% vs 0.16%) and flag a ratio over 3.

## Sources and files
Gaia DR3 field: ESA Gaia TAP (6 Dec 2026). TESS cutouts: MAST TESScut via the shared cache. TTS-0207's light curve:
`/mnt/project-files/hourly-searches/outputs/TTS-0207/tesscut_lc/331695337.npz` (the neighbours-removed version is
`data/oasis_neighbours_removed.npz`, not committed: rebuild with `scripts/s05_giant_gates.py`; project copy in hourly-searches/outputs/TTS-0210/). TIC 8.2: VizieR Harvard copy (`scripts/tic_vizier.py`, from TTS-0207). Gaia DR4
transit list: prefilter's cached copy (Heidelberg TAP, fetched 6 Dec 15:20 UTC). Gaia DR3 RV: VizieR Harvard (I/355).
DIPLO 0.8.0 in a fresh environment. Times: the analysis ran 6 Dec 2026, about 9:20-10:30 AM PT.
