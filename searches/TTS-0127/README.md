# Ultra-short-period planets around nearby orange and red dwarfs, slice 5 (clean negative)

**In plain words:** no new planet candidate. Some planets orbit so close to their star that a "year" lasts
less than a day. This run took the next 400 nearest orange and red dwarf stars after slice 4
([TTS-0126](../TTS-0126/)), 20.8 to 22.3 parsecs away (about 68 to 73 light years), and searched their TESS
light curves for dips repeating every 0.2 to 1 day. No new signal passed the cheap vetting tests. Both known
ultra-short-period planets on these stars (TOI-732.01 and TOI-6662.01) were found and matched to NASA's lists,
and the tests kept 26 of 35 fake planets planted to measure sensitivity.

Run 1 December 2026 by Claude (model `claude-opus-5-5`) for Derek, as an hourly search.

## What was searched

| | |
|---|---|
| Sample | The first 400 rows of `../TTS-0126/data/not_yet_searched.csv` (TIC dwarfs, 2,600-5,200 K, radius < 0.9 solar, T mag < 13, closer than 40 pc, sorted by distance): 20.8-22.3 pc, 337 red M dwarfs and 63 orange K dwarfs (split at 3,900 K), T mag 6.8-13.0 (`data/sample.csv`, `scripts/pick.py`) |
| Searched | All 400 stars, real and upside-down; 369 have TESS-SPOC light curves, 31 have none in the archive and are recorded as `unmeasured` |
| Periods | 0.2-1.0 days (`pmin`/`pmax` are search arguments of `transit.periodic.search`; toolkit unchanged). The vetting step re-measures each peak and can settle on a whole-number multiple, so some rows list periods above 1 day |
| Method | DIPLO 0.2.0 (the pinned toolkit), the recipe of `pipeline.search_star` with the period range above (`scripts/srch.py`); cheap vetting tests `calibration/periodic_gates_v7.yaml` (frozen, unchanged) via `pipeline.triage_star` (`scripts/triage.py`); signals per star from `pipeline.candidate_rows` and the cutoff from `pipeline.null_cutoffs`, identical for real and upside-down data (`scripts/analyse.py`) |
| Known-object lists | TOI and CTOI lists fetched 2026-12-01T07:17Z, SPOC TCEs (file date 2026-11-26) and Planetary Systems table (2026-11-30) from the toolkit cache (`data/known_lists_fetched.json`); period ratios n/m up to 10 |
| Earlier work on these stars | All 400 are beyond 20 pc, so the 20-parsec census ([TTS-0070](../TTS-0070/)) did not include them; no earlier project search covered 0.2-1 day orbits on them |

Two search workers ran slower than the others; a helper process searched the end of each slow worker's list
backwards until they met. Stars searched twice where they met kept only their first copy (real and upside-down
from the same worker; same code, same result) before vetting, so every star counts once.

## What happened (numbers from `numbers.json`, `data/toi_recovery.csv`, `data/injections.json`)

1. **Noise baseline (upside-down run, same stars):** 117 upside-down peaks above score 12 were vetted. None
   passed every other test, so the frozen cutoffs (12.0 per season / 14.86 all data) stand.
2. **Above the cutoff:** 39 signals on 20 stars.
   - 14 signals on 8 stars match a TOI or a NASA (SPOC) detection.
   - 25 signals on 14 stars were new. None passed every cheap test. First failures: odd and even dips differ 11,
     light not flat between dips 5, too weak once measured properly 4, secondary eclipse 3, carried by a single
     dip 2. One restless star, TIC 207148580, gives 6 of the 25 at unrelated periods (0.22 to 0.52 d), the mark
     of a spotted, active star rather than a planet. No signal failed only the flatness test, so none is held
     for re-checking.
3. **Known planets:** both TOIs with periods inside the search range were found above the cutoff:
   TOI-732.01 (0.768 d, score 22.9) and TOI-6662.01 (0.294 d, score 107.9). The other TOIs on these stars
   (3.2 to 12.3 d) are outside the range and were not expected.
4. **Fake planets (40 planted, 0.7-3 Earth radii, 0.2-1 d, `scripts/inject_run.py`, seed 2715):** 5 landed on
   stars with no light curve (not measured). Of the 35 measured, 34 were found above the cutoff (95% range
   85-99%) and 26 also passed every cheap test (58-86%), in line with slice 4's 25 of 37 (51-80%). Test failures
   among found fakes: secondary eclipse 3, single dip 2, odd/even 1, flatness 1, one season only 1. The smallest
   fakes (0.7-1.25 Earth radii) were found and kept 8 of 8 times (68-100%).

## What a negative here means (and doesn't)

The search and tests together keep about three in four small ultra-short-period planets around these stars, and
both known planets in range were found. A negative rules out most clean planets bigger than about Earth's size
on 0.2-1 day orbits around the 369 stars with light curves. The 31 stars without TESS-SPOC light curves were
not searched at all. No signal reached the deep tests, so NASA's full-frame detection reports were not
checked, and nothing here says NASA missed a signal.

Per-star results are in the shared verdicts table, sample `usp-kmdwarfs-s5` (run ids
`2026-12-01_usp-kmdwarfs-s5_aabffa` real, `..._bfbbea` upside-down, `..._2f5ea9` fake planets).

## Suggested test improvements

None. Fakes lost to the secondary-eclipse test (3), single-dip test (2) and one each to odd/even, flatness and
one-season are small counts, inside the ranges already logged for these gates.

## Reproduce

```bash
cd work && cp ../searches/TTS-0127/data/sample.csv . && S=../searches/TTS-0127/scripts
python3 $S/prefetch2.py                                   # warm the light-curve cache (optional)
for k in 0 1 2 3; do python3 $S/srch.py $k 4 & done; wait  # run/search_*.jsonl, run/search_inv_*.jsonl
python3 $S/triage.py run --floor 12
TT_MODEL=<model id> python3 $S/analyse.py run out [--record]
cp ../searches/TTS-0127/data/toi_in_sample.csv . && python3 $S/toi_recovery.py run out/toi_recovery.csv
for k in 0 1 2 3; do python3 $S/inject_run.py $k 4 10 2715 & done; wait
TT_MODEL=<model id> NUMBERS=out/numbers.json python3 $S/record_inject.py run out/injections.json [--record]
```
Light curves come through the toolkit's cache (`lccache`), not this folder. Raw search and vetting output is in
`data/*.jsonl.gz` (one copy per star after the helper overlap was removed). The run took about 35 minutes
(search 29 min with the fakes alongside, vetting 2 min).

## What's next

The remaining 8,168 stars of the sample (22.3-40 pc, `data/not_yet_searched.csv`) are queued as further
slices of ~400 in the hourly ledger.
