# Eclipses and transits around hot-subdwarf candidates with no ready-made light curve, TESScut slice 2: no planet; one eclipsing binary with a corrected period (2026-11-27)

**In plain words.** A hot subdwarf is the bare, very hot core of a star that lost its outer layers, often to a
close companion. It is about a fifth the size of the Sun, so a companion passing in front blocks a large share of
its light. Slice 1 (`searches/hot-subdwarfs-ffi-s1-2026-11-27/`) searched the Gaia hot-subdwarf **candidates**
(Culpan et al. 2022, brighter than Gaia G 14.5) that TESS never watched every 2 minutes, using ready-made
full-frame light curves. **637 of those stars had no ready-made light curve.** This run makes light curves for the
**200 brightest of the 637** (Gaia G 10.8-13.8, median 13.6) straight from the TESS full-frame images: a 15 x 15
pixel cutout per sector (TESScut), the light in the 3 x 3 pixels around the star, minus the sky. Only the 10-minute
(sectors 27-55) and 200-second (sector 56+) images are used, as in slice 1.

**Data.** All 200 stars got cutouts (889 star-sectors, 0 download failures after one retry; `data/fetch_log.jsonl`).
198 stars had at least one usable sector (872 sectors, median 4 per star, 33 with one sector); 2 are *unmeasured*
(no sector with 1,000 good points). One cutout carries the unusual sector number 1751 (7 days of 200-s data,
BTJD 4056-4063, TIC 75959279); it was used as it came. A 3 x 3-pixel aperture (21" pixels) also collects light from
neighbouring stars, so every depth below is **diluted**: the real dip on the star is deeper.

**Search.** Unchanged from slice 1: the hot-subdwarf search (repeating dips from 1.3 hours to 5 days, box lengths
that fit a body crossing a star a fifth the Sun's size, plus one-off dips of 20-160 minutes), the same cheap checks
(box length, dip-not-bump, at least two sectors with none dominating), and the same search on every light curve
**flipped upside down** to set the noise level.

**Result: no planet and no new candidate companion.**
- The upside-down run reached **9.60** after the cheap checks. One real star scored above it:
  **TIC 306247349** (Gaia DR3 5347227965647133184, G 13.1, very blue BP-RP -0.41), score 740.
- **TIC 306247349 is an eclipsing binary.** Its dips repeat every 0.1430839 d, but alternate dips have different
  depths (0.372% and 0.258% +- 0.004% in the aperture), in every one of the 6 good sectors (`figures/tic306247349_fold.png`,
  `data/tic306247349_bls.txt`). So the real orbit is twice as long, **0.286168 d (6.87 hours)**, with two unequal
  eclipses about 12-15 minutes long. A planet cannot make two different eclipses, so this is ruled out as a planet.
- **The eclipses are on (or within a few arcseconds of) the hot-subdwarf candidate.** Comparing the images in and
  out of eclipse, the missing light is centred 2-5" from the star in all 6 sectors (`data/tic306247349_pixels.txt`,
  `figures/tic306247349_pixels.png`); the nearest catalogued Gaia stars are 16-31" away. If all the missing light
  comes from this star, the eclipses take about **8% and 6%** of its light (averaged over the 10-minute / 200-second
  exposures, so the true depths are larger). Between eclipses the light is flat to about 0.02% in the aperture: no
  large "reflection" glow from a heated companion.
- **Already catalogued as an eclipsing binary, but with a different period.** VSX lists the star as a Gaia DR3
  eclipsing binary with P = 0.239391 d (from Gaia's sparse sampling). TESS's period (0.286168 d) does not match it or
  a simple fraction of it. It is not in the hot-subdwarf binary and variability lists we checked
  (`scripts/s04_lit.py`), the TOI/CTOI lists or SPOC's TCE list (`data/known_matches.csv`). A hot subdwarf in a
  6.9-hour eclipsing orbit with short eclipses and no reflection glow would point to a compact companion (for example
  a white dwarf), which would be worth a closer look; it could also be a blend with an unresolved star. **Queued for
  follow-up** (Gaia epoch photometry, ZTF, a light-curve model); no claim made here.
- The other strongest real signals (the 9 next-highest stars) failed the cheap checks: smooth waves (as strong
  upside down as right way up) or boxes too long for a hot subdwarf. 7 of the 9 stars are already listed as
  variable in VSX on the star itself (TIC 49547169, 68265412, 68673218, 139680713 = IM Eri, 322080148, 380460749,
  392580294), though our periods do not match the listed ones; 2 are **not in VSX within 60"**: TIC 54514785
  (0.0983 d) and TIC 235160288 (0.0683 d). Not transits; queued with the other unexplained hot-subdwarf waves.
- **One-off dips: none.** Deepest real one 575.8, upside-down maximum 1,261.0.

**Strict level.** The frozen hot-subdwarf cutoff (score 1,354, `calibration/sdb_gates_v1.yaml`, set on 2-minute data)
is not reached by anything here. This slice's own upside-down level (9.60) was used to pick stars to check by hand;
no cutoff file was added or changed.

**Sensitivity.** 200 fake planets were hidden in these light curves and the unchanged search run again: **156 found
(78%), 102 passed every check at this slice's own level (51%)**, 28 at the frozen strict level. By size: 11 Earth radii
20/34 passed, 6 Re 26/39, 3 Re 24/38, 1.5 Re 25/49, 0.8 Re 7/40 (`data/inj_own.txt`). Most found-but-rejected fakes
failed the "at least two sectors, no sector dominates" check (46).

**Not done (queued):** the other 437 stars with no ready-made light curve (Gaia G 13.8-14.5); a closer look at
TIC 306247349; the two uncatalogued waves.

Files: `numbers.md` (every number and its source file), `scripts/` (copied from slice 1; changes noted in each
docstring), `data/`, `figures/`. Run order: copy `data/sample.csv.gz` to `sample.csv` and `data/tics.txt` to
`tics.txt`; `s02_tesscut.py sample.csv` (TESScut through lccache; with 200 stars the local bulk cache needs
`LCCACHE_BULK_CAP_GB=40`, see the note below), `SAMPLE=sample.csv s03_search.py T tics.txt`, `s07_gates_apply.py T`,
`s04_lit.py`, `s04_known.py`, `s05_inject.py 200 37`, `s06_inject_eval.py results/inject_37.csv 9.600412336468441`
(and 1354.10), `s11_bls_306247349.py`, `s12_pixels_306247349.py`, `s09_verdicts.py`. Scripts write `results/` (copied into `data/` here). Sample: slice 1's
`data/sample.csv.gz` minus its `data/tics_qlp.txt`, sorted by Gaia G (`data/remaining_637.csv.gz`), first 200.
TOI list fetched 2026-11-27T03:08Z, CTOI 2026-11-27T03:27Z. Verdicts table sample
`hot-subdwarfs-culpan22-candidates-g145-no2min-tesscut-s2` (runs `..._07faef` real, `..._22a522` upside-down).
Run note: TESScut cutouts of 200-s sectors are ~50 MB each; 200 stars filled ~32 GB of local cache and hit
lccache's 30 GB local cap on 16 stars (re-fetched with the cap raised). The next slice should plan for that.
AI assistance: search, vetting and write-up by Claude (model id in `provenance.json` and the verdicts table).
