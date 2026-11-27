# Eclipses and transits around hot-subdwarf candidates with no ready-made light curve, TESScut slice 3a: no planet; the one strong signal is a published eclipsing binary (2026-11-27)

**In plain words.** A hot subdwarf is the bare, very hot core of a star that lost its outer layers, often to a
close companion. It is about a fifth the size of the Sun, so a companion passing in front blocks a large share of
its light. Slice 1 (`searches/hot-subdwarfs-ffi-s1-2026-11-27/`) searched the Gaia hot-subdwarf **candidates**
(Culpan et al. 2022, brighter than Gaia G 14.5) that TESS never watched every 2 minutes; 637 of them had no
ready-made light curve. Slice 2 (`searches/hot-subdwarfs-tesscut-s2-2026-11-27/`) made light curves for the 200
brightest of those 637 straight from the TESS full-frame images. **This run does the next 200 (rows 201-400 of
slice 2's `data/remaining_637.csv.gz`, Gaia G 13.85-14.23, median 14.07)** with the same scripts, unchanged
except for this slice's own numbers (noted in each docstring).

**Data.** All 200 stars got cutouts (929 star-sectors, 0 download failures; `data/fetch_log.jsonl`). 196 stars had
at least one usable sector (880 sectors, median 4 per star, 28 with only one sector); 4 are *unmeasured* (TIC
376502594, 404505165, 154370328, 173471839: no sector with 1,000 good points or a positive background-subtracted
flux). The light in a 3 x 3-pixel aperture (21" pixels) also includes neighbouring stars, so every depth below is
**diluted**: the real dip on the star is deeper.

**Search.** Unchanged from slices 1 and 2: the hot-subdwarf search (repeating dips from 1.3 hours to 5 days, box
lengths that fit a body crossing a star a fifth the Sun's size, plus one-off dips of 20-160 minutes), the same cheap
checks (box length, dip-not-bump, at least two sectors with none dominating), and the same search on every light
curve **flipped upside down** to set this slice's noise level.

**Result: no planet and no new candidate companion.**
- The upside-down run reached **82.83** after the cheap checks, set by a 1.0009-day pattern on TIC 341475471 (a
  one-day period is a typical instrument/background pattern); the next highest upside-down signal was 12.8. One real
  star scored above 82.83: **TIC 33743252** (Gaia DR3 2943004023214007424, G 14.0, very blue BP-RP -0.24),
  score 2,005 (also above the strict 2-minute level of 1,354).
- **TIC 33743252 is an eclipsing binary that is already published.** The search found dips every 0.2441821 d, but
  alternate dips are very different: **7.97% and 0.26% (+-0.02%)** in the aperture, the same in all 5 sectors
  (`data/tic33743252_bls.txt`, `figures/tic33743252_fold.png`). So the orbit is **0.488364 d (11.7 hours)**, with a
  deep eclipse, a shallow one half an orbit later, and a smooth brightening around the shallow one: the classic
  "HW Vir" pattern of a hot subdwarf with a small cool star whose facing side it heats. A planet cannot make two
  different eclipses, so this is ruled out as a planet. It is listed as an HW Vir candidate by Sahoo et al. 2020
  (MNRAS 499, 5508, table 4, P 0.4886 d, from TESS sector 6) and as an HW Vir system in a 2025 A&A paper
  (2025A&A...693A.268, period 11.7207 h); VSX has it as a Gaia DR3 variable with P 0.488362 d. Our period agrees.
  Our literature step (`scripts/s04_lit.py`) missed it because it reads only tables 1-2 of Sahoo et al. 2020 and not
  the 2025 catalogue; it was found with a SIMBAD/VizieR look-up by hand (Harvard mirrors).
- The other strongest real signals failed the cheap checks (smooth waves, or boxes too long for a hot subdwarf).
  Most sit at a period (or half a period) of a variable star listed in VSX 22-52" away, i.e. light from a neighbour
  in the aperture (TIC 360220395 = V1049 Ara at 22", 437141572, 53746254, 13929373), or on the star itself
  (TIC 400919731, VSX 0.289695 d). Not explained by a catalogue entry within 60": TIC 93734046 (0.2536 d wave,
  one sector dominates) and TIC 455370684 (0.8441 d, passes the cheap checks at score 39.1, below this slice's
  noise level); TIC 346880258 (0.2272 d) and 284715225 (0.5452 d) have VSX neighbours with no period. Not transits.
- **One-off dips: none.** Deepest real one 511.9, upside-down maximum 1,096.9.

**Strict level.** The frozen hot-subdwarf cutoff (score 1,354, `calibration/sdb_gates_v1.yaml`, set on 2-minute data)
is reached only by the published HW Vir star. This slice's own upside-down level (82.83) was used to pick stars to
check by hand; no cutoff file was added or changed.

**Sensitivity.** 200 fake planets were hidden in these light curves and the unchanged search run again: **154 found
(77%), 82 passed every check at this slice's own level (41%)**, 20 at the strict 2-minute level. By size: 11 Earth
radii 34/42 passed, 6 Re 20/34, 3 Re 19/32, 1.5 Re 7/40, 0.8 Re 2/52 (`data/inj_own.txt`). The fainter stars and
the higher noise level (82.83 here vs 9.60 in slice 2) cost small fakes: 1.5 Re passed 25/49 in slice 2. Most
found-but-rejected fakes failed the "at least two sectors, no sector dominates" check (41).

**Not done (queued):** the last 237 stars with no ready-made light curve (rows 401-637, Gaia G 14.23-14.5).

Files: `numbers.md` (every number and its source file), `scripts/` (copied from slice 2; changes noted in each
docstring), `data/`, `figures/`. Run order (in a work folder): `zcat data/sample.csv.gz > sample.csv`, write its
`tic` column to `tics.txt`; `LCCACHE_BULK_CAP_GB=45 s02_tesscut.py sample.csv` (~5 min, ~30 GB of local cutouts),
`SAMPLE=sample.csv s03_search.py T tics.txt` (15 s), `s07_gates_apply.py T`, `s04_lit.py` (writes `dl/lit/`),
`s04_known.py`, `s05_inject.py 200 38`, `s06_inject_eval.py results/inject_38.csv 82.82820394792611` (and 1354.10),
`s11_bls_33743252.py`, `s09_verdicts.py`. Scripts write `results/` (copied into `data/` here). Needs
`riptide-ffa==0.2.7` on top of `requirements.lock`. TOI list fetched 2026-11-27T03:08:43Z, CTOI 2026-11-27T03:27:41Z
(cached). Verdicts table sample `hot-subdwarfs-culpan22-candidates-g145-no2min-tesscut-s3a` (runs `..._ea5729` real,
`..._7adc84` upside-down).
AI assistance: search, vetting and write-up by Claude (model id in `provenance.json` and the verdicts table).
