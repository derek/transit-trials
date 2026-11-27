# Eclipses and transits around hot-subdwarf candidates with no ready-made light curve, TESScut slice 3b: no planet; the one strong signal is light from a neighbouring eclipsing binary (2026-11-27)

**In plain words.** A hot subdwarf is the bare, very hot core of a star that lost its outer layers, often to a
close companion. It is about a fifth the size of the Sun, so a companion passing in front blocks a large share of
its light. Slices 2 and 3a (`searches/hot-subdwarfs-tesscut-s2-2026-11-27/`, `searches/hot-subdwarfs-tesscut-s3a-2026-11-27/`)
made light curves straight from TESS full-frame images for the first 400 of 637 Gaia hot-subdwarf candidates
(Culpan et al. 2022, brighter than Gaia G 14.5) that have no ready-made TESS light curve. **This run does the last
237 (rows 401-637 of slice 2's `data/remaining_637.csv.gz`, Gaia G 14.23-14.50, median 14.37)**, which finishes
that list. Scripts are slice 3a's, unchanged except this slice's own numbers and one fix to the literature step (below).

**Data.** All 237 stars got cutouts (1,148 star-sectors, 0 download failures; `data/fetch_log.jsonl`). 235 stars had
at least one usable sector (1,109 sectors, median 4 per star, 22 with only one sector); 2 are *unmeasured* (TIC
315630592, 71841866: no sector with 1,000 good points or a positive background-subtracted flux). The light in a
3 x 3-pixel aperture (21" pixels) includes neighbouring stars, so every depth is **diluted**.

**Search.** Unchanged: the hot-subdwarf search (repeating dips from 1.3 hours to 5 days, box lengths that fit a body
crossing a star a fifth the Sun's size, plus one-off dips of 20-160 minutes), the same cheap checks (box length,
dip-not-bump, at least two sectors with none dominating), and the same search on every light curve **flipped upside
down** to set this slice's noise level.

**Result: no planet and no new candidate companion.**
- The upside-down run reached **10.47** after the cheap checks (TIC 271205915, a 4.4-day pattern). One real star scored
  above it: **TIC 389742049** (Gaia DR3 4659994509217926656, G 14.5), score 155 at 0.32893 d, 28 sectors.
- **TIC 389742049's signal comes from a neighbour.** Gaia DR3 4659995265132170496, a fainter star (G 17.7) 36 arcsec away,
  inside our 3 x 3-pixel aperture, is a catalogued Gaia DR3 eclipsing binary with period 0.328925 d (Gaia frequency
  3.0402039 per day; VSX the same). Our period, 0.32893 d, matches it to 0.002%. The strongest peak on this star was half
  that period and failed the box-length check. So this is ruled out: neighbour light, not something orbiting the hot
  subdwarf. (VSX also lists the hot subdwarf itself as variable at 0.0617 d, which is a different signal.)
- The other strong real signals failed the cheap checks (smooth waves, or boxes too long for a hot subdwarf). Several
  sit at twice the period of a VSX variable 23-48 arcsec away, i.e. neighbour light again (TIC 173744113, 312139235,
  258233590, 362169861), or at the period of a VSX entry on the star itself (TIC 171215892, 0.21907 d). Not explained
  by a catalogue entry: **TIC 220490049** (Gaia EDR3 6491685395361112832, G 14.25), a strong smooth wave at 0.0697 d
  (100 minutes, score 816, all 7 sectors) with harmonics; a nearby VSX star 12.7" away has a different period
  (0.02496 d). A smooth wave is not a transit; it could be a heated companion or a pulsation, queued for a look.
- **One-off dips: none.** Deepest real one 331.0, upside-down maximum 1,662.3.

**Strict level.** The frozen hot-subdwarf cutoff (score 1,354, `calibration/sdb_gates_v1.yaml`, set on 2-minute data) is
reached by nothing here. This slice's own upside-down level (10.47) was used to pick stars to check by hand; no cutoff
file was added or changed.

**Sensitivity.** 200 fake planets were hidden in these light curves and the unchanged search run again: **165 found
(83%), 104 passed every check at this slice's own level (52%)**, 25 at the strict 2-minute level. By size: 11 Earth radii
37/50 passed, 6 Re 31/40, 3 Re 19/40, 1.5 Re 12/34, 0.8 Re 5/36 (`data/inj_own.txt`). Most found-but-rejected fakes
failed the "at least two sectors, no sector dominates" check (48).

**Literature step fixed.** Slice 3a found that `scripts/s04_lit.py` missed a published HW Vir binary because it read only
tables 1-2 of Sahoo et al. 2020. This copy also reads Sahoo et al. 2020 tables 3-5 and the 2025 HW Vir catalogue
(J/A+A/693/A268, tables A4-A9), and `s04_known.py` reads their period columns (PerG, PerT). No sample star matched any
published list within 5 arcsec. This is a search-folder script, not a gate or cutoff change.

**Disk.** 1,148 cutouts took ~42 GB of local disk (~0.18 GB per star; set `LCCACHE_BULK_CAP_GB=52`, check `df` first);
download took 7.5 minutes on 6 threads, the search 29 s.

Files: `numbers.md` (every number and its source file), `scripts/`, `data/`. Run order (in a work folder):
`zcat data/sample.csv.gz > sample.csv`, `cp data/tics.txt .`; `LCCACHE_BULK_CAP_GB=52 s02_tesscut.py sample.csv`,
`SAMPLE=sample.csv s03_search.py T tics.txt`, `s07_gates_apply.py T`, `s04_lit.py` (writes `dl/lit/`), `s04_known.py`,
`s05_inject.py 200 39`, `s06_inject_eval.py results/inject_39.csv 10.469598811954572` (and 1354.10), `s09_verdicts.py`.
Needs `riptide-ffa==0.2.7` on top of `requirements.lock`. TOI list fetched 2026-11-27T03:08:43Z, CTOI
2026-11-27T03:27:41Z (cached). Verdicts table sample `hot-subdwarfs-culpan22-candidates-g145-no2min-tesscut-s3b`
(runs `..._68783f` real, `..._25508c` upside-down).
AI assistance: search, vetting and write-up by Claude (model id in `provenance.json` and the verdicts table).
