# TTS-0071: Eclipses on Gaia "dark partner" binaries (follow-up of TTS-0067)

**Result: 26 of the 38 stars show repeating eclipses; 12 of those were already known (catalogued eclipsing
binaries, NASA detections, or light from a bright eclipsing star next door), and 14 are not in any catalogue we
checked. These 14 are leads for possible triple stars, not new discoveries yet.** No planet candidate was involved.

## The idea in plain words
Gaia sees these 38 stars wobble around a partner that gives off too little light to be an ordinary star
(TTS-0067 picked them as possible white dwarfs). But TTS-0067's upside-down run found deep dips in their TESS
light curves, and a white dwarf cannot dim a star by several percent. So either the "dark" partner is really a
close pair of stars that eclipse each other (two faint stars together give less light than one star of the
same total mass, which fools the "too dark" test), or the star itself is an eclipsing pair, or light from a
neighbour leaks in. A close eclipsing pair plus a third star on Gaia's long orbit is a **triple star**, our
best-yielding kind of find (Carousel, Trinity, Metronome, Jitter, Waltz, Beacon). This run asks, for each of
the 38: do the dips repeat, at what period, and are they already known?

## Sample (scripts/s01_sample.py)
The 38 stars of `searches/TTS-0067/data/deep_dips.csv` (dips deeper than 0.5%), with their Gaia DR3 orbits
(periods 80-1000 days, G 9.1-13.9): `data/sample.csv`.

## Method (all toolkit code unchanged)
1. **Search** (scripts/s02_search.py): the toolkit's periodic search (`tools/transit`, `periodic.search`,
   0.5-day period floor) on every star, right way up and upside down (the null), identical settings, masking
   signals above the frozen `periodic_gates_v6` score cutoffs (semi 12.0, coherent 14.86) to look for more.
   0 stars unmeasured.
2. **Vet** (scripts/s04_triage.py): every peak measured and run through the frozen periodic gates
   (`pipeline.triage_star`, copies dropped with `pipeline.candidate_rows`, cutoffs from `pipeline.null_cutoffs`).
   The upside-down run did not raise the cutoffs (2 null signals passed the other gates, both below the cutoff;
   `data/null_cutoffs.json`). The planet gates reject every eclipse here (too big, secondary eclipses, odd/even
   differences), as they should; we use them only for the measurements.
3. **"Repeating eclipse" rule** (scripts/s05_analyse.py), the same for real and upside-down runs: score above
   the null cutoff, depth over 0.3%, at least 3 dips, and no single dip carrying half the signal.
   *Changed once, openly:* the first version asked for 2 dips; on the upside-down run 6 two-dip events
   passed it (7 of 38 stars), so it was tightened to 3 dips + the single-dip limit for both runs before any
   star was classified. With the final rule: **real 26 of 38 stars, upside-down 1 of 38** (TIC 394452884, a
   known 0.30-day contact binary whose brightness peaks look like dips when flipped: real variability, not noise).
4. **Catalogue checks** (scripts/s03_catalogues.py; no outages): TESS eclipsing-binary catalogue (Prsa+2022
   TIC list, `searches/TTS-0001/data/tessebs_tic.txt`), TOI/CTOI/SPOC TCE lists (`known.for_star`, periods matched
   at ratios n/m up to 10 within 0.3%; list dates in `data/catalogue_fetched.json`), AAVSO VSX within 2' and the
   Gaia DR3 eclipsing-binary table within 2' (`lccache`). For the 14 uncatalogued stars also NASA's full-frame
   detection reports at MAST (`known.ffi_check`, scripts/s07_ffi_check.py, fetched 2026-11-29 07:15 UTC): none
   has one.

## What we found (`data/stars.csv`)
| Class | Stars |
| --- | --- |
| Uncatalogued repeating eclipse (lead) | 14 |
| Known to NASA (TOI or TCE at the same period) | 8 |
| Known eclipsing binary on the star (VSX/KELT/ASAS; 2 of them faster than the search's 0.5-day floor) | 5 |
| Light from a known eclipsing star nearby (CW Eri, 115" away, 3 magnitudes brighter) | 1 |
| No repeating eclipse (single dips or sector-edge ramps) | 10 |

**The 14 leads** (eclipse period much shorter than Gaia's orbit in every case, which is what a triple looks like):

| TIC | Gaia orbit (d) | Eclipse period (d) | Depth | Note |
| --- | --- | --- | --- | --- |
| 54041318 | 288 | 1.049 | 4.1% | odd/even differ: true period probably 2.098 d |
| 79317673 | 294 | 6.172 | 1.2% | odd/even differ: probably 12.344 d |
| 158273850 | 214 | 8.303 | 0.8% | |
| 229078864 | 569 | 0.969 | 0.9% | |
| 233938738 | 668 | 5.590 | 0.7% | |
| 242946328 | 763 | 3.037 | 2.5% | odd/even differ: probably 6.073 d |
| 244094648 | 526 | 0.923 | 1.0% | strongly variable light curve: period may be an artefact |
| 282528287 | 242 | 5.130 | 0.6% | only 9 dips |
| 304862653 | 943 | 0.801 | 3.3% | strongly variable light curve; several unrelated periods |
| 307438724 | 198 | 11.125 | 0.7% | |
| 324115214 | 261 | 0.562 | 2.8% | odd/even differ: probably 1.123 d |
| 368951522 | 171 | 1.555 | 0.7% | odd/even differ: probably 3.111 d |
| 399694500 | 612 | 0.944 | 2.1% | |
| 464413844 | 961 | 1.407 | 1.4% | only 4 dips |

**What is not checked yet**, so none of these is a candidate: which star in the TESS pixels actually dims
(pixel/centroid test; TESS pixels are 21" wide), the literature (in particular Czavalinga et al. 2023, who
cross-matched Gaia DR3 orbits with known eclipsing binaries, and the Gaia DR3 variability classifier), eclipse
shapes and whether the eclipse timing drifts with Gaia's orbit (light-travel time), which would prove the third
star. "Not in the catalogues we checked" never means new (AGENTS.md). Follow-up queued in the hourly ledger;
the strongest leads are also natural DR4 tests (ledger B5).

TTS-0067's strongest dips: TIC 79317673 and 307438724 are leads above; TIC 212773679 is the known KELT
eclipsing binary (5.488 d); TIC 406343246 (13% dips, sectors 1, 27, 67) and TIC 158273850's deepest dips do not
repeat on any period the search found, so they stay single events.

## Records
- Verdicts: runs `2026-11-29_gaia-dark-partner-eclipses-s1_99dd24` (real) and `_465468` (upside-down):
  `search.screened`, `novelty.known_object`, `gaia.eb_neighbour` and an information-only `verdict` per star;
  the 2 upside-down signals that passed every gate but the score are written with `null_survivor`. These rows
  give `source` = `searches/TTS-0070/README.md`: the run was renumbered TTS-0071 after writing them, because
  TTS-0070 was already taken by an open pull request (the 20 pc census); the table is never edited.
- Numbers: `numbers.json` (recompute with `python3 scripts/s05_analyse.py`).
- No fake eclipses planted: this run characterises dips already seen, it does not claim a search limit.

## Rerun
In the repo: `python3 searches/TTS-0071/scripts/s01_sample.py`, then
`NUMBA_NUM_THREADS=1 python3 .../s02_search.py`, `s03_catalogues.py`, `s04_triage.py`, `s05_analyse.py`,
`s07_ffi_check.py`, `TT_MODEL=<model> s06_verdicts.py`. Light curves come through `lccache` (~1 min total for
38 stars on 4 cores; vetting ~15 min, most of it waiting on shared-folder cache writes).
