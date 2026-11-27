# Eclipses and transits around hot-subdwarf candidates with no 2-minute TESS data: clean negative (2026-11-27)

**In plain words.** A hot subdwarf is the bare, very hot core of a star that lost its outer layers, often to a
close companion. It is about a fifth the size of the Sun, so a red dwarf passing in front blocks 10-50% of its
light, and a planet or brown dwarf would make a 1-25% dip. The three earlier hot-subdwarf searches
(`searches/hot-subdwarfs-2026-11-27/`, `-s2a-`, `-s2b-`) covered the **known** hot subdwarfs that TESS watched
every 2 minutes. This hourly run takes the **candidate** list instead (Culpan et al. 2022, 61,585 Gaia stars that
look like hot subdwarfs), brighter than Gaia G 14.5 (2,479 stars), and keeps the **1,076 that TESS never watched at
2-minute cadence and that no earlier search here covered**. For those, the only TESS data are the full-frame images,
taken every 10 minutes (sectors 27-55) or 200 seconds (sectors 56 and later). We skipped the 30-minute images of
the first two years: a 10-20-minute eclipse is mostly smeared out in a 30-minute exposure.

**Which stars have light curves.** TESScut says 1,043 of the 1,076 fall in at least one 10-min/200-s sector
(5,059 star-sectors). NASA's own full-frame light curves (TESS-SPOC) exist for only **16** of them, so we used the
MIT Quick-Look Pipeline (QLP) light curves instead: **406 stars** (1,635 sectors; 399 with a usable sector, median
3 sectors, Gaia G 7.0-13.8, median 12.7). The other **637 stars have no ready-made light curve** and are recorded as
*unmeasured* (they need photometry cut straight from the images; queued).

**Search.** Unchanged hot-subdwarf search from the earlier slices (repeating dips from 1.3 hours to 5 days, box
lengths that fit a body crossing a star a fifth the Sun's size, plus one-off dips), with two changes for full-frame
data: each sector is searched at its own cadence (the shortest box is one exposure), and one-off dips use boxes of
20-160 minutes. Light curves: QLP's corrected flux (KSPSAP_FLUX, or DET_FLUX in sector 91+ files). The same search on
every light curve **flipped upside down** (where any "dip" is fake) sets the noise level.

**Result: nothing new that could be a planet or a companion of the hot subdwarf.**
- The upside-down run reached a score of only **8.40** after the cheap checks (no big variable star distorted it
  this time). Three real stars scored above it:

| Star | Period (d) | Score | What it is |
|---|---|---|---|
| TIC 155486257 (Gaia EDR3 5694312656607678464, G 13.7) | 1.190643 | 94.9 at 1.1906 (111 at half that, 0.595, too long a box) | **an eclipsing binary**: two unequal eclipses per orbit, 1.31% and 0.71% deep, half an orbit apart (`figures/tic155486257_eclipses.png`). Not in VSX, the Gaia eclipsing-binary list, the TOI list or NASA's TCE list. Gaia flags the star as a likely binary (RUWE 7.8). Ruled out as a planet (secondary eclipse); possibly an unlisted eclipsing binary, but we have not checked which star in the 21"-pixel aperture it is on. |
| TIC 779908992 | 2.349 | 25.7 | noise: no dip in the fold (`figures/fold_779908992.png`) |
| TIC 388903178 | 0.755 | 8.9 | noise: just above the noise level, fold flat to 0.02% |

- The strongest real signal that failed only the box-length check, TIC 236629800 at 0.421 d (a 1.2% dip), is
  1/4 of the period of a catalogued eclipsing binary 66" away (ASASSN-V J210009.26+322304.1, 1.6842 d, VSX): its
  light leaks into this star's aperture.
- Apart from these two stars, the ten strongest real signals (scores 98-449) are smooth waves, as bright on the flipped light curve as
  on the real one (the dip/bump check), so they are pulsations or the "reflection" glow of a heated companion, not
  eclipses. Catalogue check (`data/known_matches_strong_waves.csv`, VSX within 60"): 4 are catalogued on the star or
  a neighbour (TIC 64329678 = ASASSN-V J072531.69-052307.6 at 0.05915 d; TIC 440388793 = ATO J089.8611+45.3213, no period listed; TIC 126103374 and TIC 134652401 match
  periods of VSX neighbours 41" and 55" away). **Six are not in VSX or the hot-subdwarf variability papers we
  checked**: TIC 363747758 (0.1191 d), 1879470400 (0.0875 d), 447994235 (0.1020 d), 36028008 (0.1058 d),
  159655742 (0.0576 d) and 30989907 (0.0739 d; a VSX star at the same position lists 0.290 d, not a simple
  multiple). These are not transits; whether they are heated-companion binaries, pulsating stars or light from a
  neighbour is a separate question (queued).
- **One-off dips: none.** Deepest real one scored 82.7, the upside-down maximum 263.6.

**Strict level.** The frozen hot-subdwarf cutoff (score 1,354, `calibration/sdb_gates_v1.yaml`) was set on 2-minute
data by one large variable star; no real signal here reaches it. We used this slice's own upside-down level (8.40)
to pick stars to check by hand and make no claim from it; no cutoff file was added or changed.

**Sensitivity.** 200 fake planets were hidden in the real QLP light curves (exposure-averaged boxes) and the
unchanged search run again: **156 found (78%), 104 passed every check at this slice's own level (52%)**, 15 at the
frozen strict level. By size: 11 Earth radii 29/42 passed, 6 Re 25/46, 3 Re 25/34, 1.5 Re 21/41, 0.8 Re 4/37.
Most found-but-rejected fakes failed the "at least two sectors, no sector dominates" check (47).

**Not done (queued):** the 637 stars with no QLP/TESS-SPOC light curve (TESScut photometry); the 30-minute sectors
1-26; candidates G 14.5-16; which star in the aperture carries TIC 155486257's eclipses (Gaia neighbours, pixel
centroids).

Files: `numbers.md` (every number and its source file), `scripts/` (copied from the slice-2b folder; changes noted
in each docstring), `data/`, `figures/`. Run order: `s01b_sectors.py` (TESScut sectors, run on `no2m_all.csv` =
`data/sample_all_no2min.csv.gz`), `s02_fetch.py sample.csv qlp` (also `tess-spoc`: 16 stars), `SAMPLE=sample.csv
s03_search.py F tics.txt` (`data/tics_qlp.txt`), `s07_gates_apply.py F`, `s04_lit.py`, `s04_known.py`,
`s04c_known_waves.py`, `s05_inject.py 200 31`, `s06_inject_eval.py results/inject_31.csv 8.399569331177872` (and
1354.10), `s08_fold.py`, `s10_refine_155486257.py`, `s09_verdicts.py`. Scripts read `results/` (copied into `data/`
here). Light curves come back with `s02_fetch.py` (lccache). Sample: `/mnt/project-files/extra-search-b/hotsd_culpan2022_g145_tic.csv`
(Culpan+2022 hotsd, G < 14.5, TIC-matched); 2-minute stars removed with the TESS 2-min target lists S1-S100
(tess.mit.edu/public/target_lists/2m/). TOI list fetched 2026-11-27T03:08Z, CTOI 2026-11-27T03:27Z. Verdicts table
sample `hot-subdwarfs-culpan22-candidates-g145-no2min-qlp-ffi` (runs `..._3b53b7` real, `..._fb0f40` upside-down).
Run note: `s02_fetch.py` skips lccache's whole-shared-folder size walk (it blocked every thread for minutes over the
network mount; see the comment in the script).
AI assistance: search, vetting and write-up by Claude (model id in `provenance.json` and the verdicts table).
