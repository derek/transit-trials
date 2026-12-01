# Ultra-short-period planets around nearby orange and red dwarfs, slice 4 (clean negative)

**In plain words:** no new planet candidate. Some planets orbit so close to their star that a "year" lasts
less than a day. This run took the next 400 nearest orange and red dwarf stars after slice 3
([TTS-0124](../TTS-0124/)), 18.9 to 20.7 parsecs away (about 62 to 68 light years), and searched their TESS
light curves for dips repeating every 0.2 to 1 day. No new signal passed the cheap vetting tests. All four
known ultra-short-period planets on these stars (TOI-696.01, TOI-1078.01, TOI-6255.01 and TOI-6324.01) were
found and matched to NASA's lists, and the tests kept 25 of 37 fake planets planted to measure sensitivity.

Run 1 December 2026 by Claude (model `claude-opus-5-5`) for Derek, as an hourly search.

## What was searched

| | |
|---|---|
| Sample | The first 400 rows of `../TTS-0124/data/not_yet_searched.csv` (TIC dwarfs, 2,600-5,200 K, radius < 0.9 solar, T mag < 13, closer than 40 pc, sorted by distance; the 7 stars slice 3 did not reach come first): 18.9-20.7 pc, 335 red M dwarfs and 65 orange K dwarfs (split at 3,900 K), T mag 6.6-13.0 (`data/sample.csv`, `scripts/pick.py`) |
| Searched | All 400 stars, real and upside-down; 364 have TESS-SPOC light curves, 36 have none in the archive and are recorded as `unmeasured` |
| Periods | 0.2-1.0 days (`pmin`/`pmax` are search arguments of `transit.periodic.search`; toolkit unchanged). The vetting step re-measures each peak and can settle on a whole-number multiple, so some rows list periods above 1 day |
| Method | DIPLO 0.2.0 (the pinned toolkit), the recipe of `pipeline.search_star` with the period range above (`scripts/srch.py`); cheap vetting tests `calibration/periodic_gates_v7.yaml` (frozen, unchanged) via `pipeline.triage_star` (`scripts/triage.py`); signals per star from `pipeline.candidate_rows` and the cutoff from `pipeline.null_cutoffs`, identical for real and upside-down data (`scripts/analyse.py`) |
| Known-object lists | TOI and CTOI lists fetched 2026-12-01T07:17Z, SPOC TCEs (file date 2026-11-26) and Planetary Systems table (2026-11-30) from the toolkit cache (`data/known_lists_fetched.json`); period ratios n/m up to 10 |
| Earlier work on these stars | The 223 stars closer than 20 pc were searched in the 20-parsec census ([TTS-0070](../TTS-0070/)) with the toolkit default periods, which start at 0.5 days; the other 177 (20.0-20.7 pc) had not been searched by the project. This run covers 0.2-0.5 days on all 400 for the first time |

Two search workers ran slower than the others; a helper process searched the end of each slow worker's list
backwards until the two met. Seven stars were searched twice where they met; the second copies were dropped
before vetting (same code, same result), so every star counts once.

## What happened (numbers from `numbers.json`, `data/toi_recovery.csv`, `data/injections.json`)

1. **Noise baseline (upside-down run, same stars):** 97 upside-down peaks above score 12 were vetted. None
   passed every other test, so the frozen cutoffs (12.0 per season / 14.86 all data) stand.
2. **Above the cutoff:** 57 signals on 27 stars.
   - 19 signals on 13 stars match a TOI or a NASA (SPOC) detection.
   - 38 signals on 17 stars were new. None passed every cheap test. First failures: too weak once measured
     properly 27, light not flat between dips 4, odd and even dips differ 3, secondary eclipse 2, one season only 1,
     carried by a single dip 1. Four restless stars give 23 of the 38 (TIC 38462406, 345778835 and 356306225 six
     each, TIC 15502880 five), at unrelated periods: the mark of spotted, active stars, not of a planet. No signal
     failed only the flatness test, so none is held for re-checking.
3. **Known planets:** all four TOIs with periods inside the search range were found above the cutoff:
   TOI-696.01 (0.860 d, score 42.3), TOI-1078.01 (0.518 d, 51.3), TOI-6255.01 (0.238 d, 40.5) and
   TOI-6324.01 (0.279 d, 80.5). TOI-696.02 (3.69 d) also turned up when the vetting step re-measured a peak.
   The other TOIs on these stars (2.2 to 1,071 d) are outside the range and were not expected.
4. **Fake planets (40 planted, 0.7-3 Earth radii, 0.2-1 d, `scripts/inject_run.py`, seed 2614):** 3 landed on
   stars with no light curve (not measured). Of the 37 measured, 33 were found above the cutoff (95% range
   75-96%) and 25 also passed every cheap test (51-80%), in line with slice 3's 22 of 34 (48-79%). Test failures
   among found fakes: flatness 4, secondary eclipse 2, one season only 2. Two more were found below the cutoff.
   The smallest fakes on the shortest orbits (0.7-1.25 Earth radii, 0.2-0.5 d) were found 5 of 8 times (31-86%).

## What a negative here means (and doesn't)

The search and tests together keep about two in three small ultra-short-period planets around these stars, and
every known planet in range was found. A negative rules out most clean planets bigger than about Earth's size
on 0.2-1 day orbits around the 364 stars with light curves. The 36 stars without TESS-SPOC light curves were
not searched at all. No signal reached the deep tests, so NASA's full-frame detection reports were not
checked, and nothing here says NASA missed a signal.

Per-star results are in the shared verdicts table, sample `usp-kmdwarfs-s4` (run ids
`2026-12-01_usp-kmdwarfs-s4_8b6930` real, `..._c42375` upside-down, `..._b6e28f` fake planets).

## Suggested test improvements

None. Fakes lost to the flatness test (4), secondary-eclipse test (2) and one-season test (2) are small
counts, inside the ranges already logged for these gates.

## Reproduce

```bash
cd work && cp ../searches/TTS-0126/data/sample.csv . && S=../searches/TTS-0126/scripts
python3 $S/prefetch2.py                                   # warm the light-curve cache (optional)
for k in 0 1 2 3; do python3 $S/srch.py $k 4 & done; wait  # run/search_*.jsonl, run/search_inv_*.jsonl
python3 $S/triage.py run --floor 12
TT_MODEL=<model id> python3 $S/analyse.py run out [--record]
cp ../searches/TTS-0126/data/toi_in_sample.csv . && python3 $S/toi_recovery.py run out/toi_recovery.csv
for k in 0 1 2 3; do python3 $S/inject_run.py $k 4 10 2614 & done; wait
TT_MODEL=<model id> NUMBERS=out/numbers.json python3 $S/record_inject.py run out/injections.json [--record]
```
Light curves come through the toolkit's cache (`lccache`), not this folder. Raw search and vetting output is in
`data/*.jsonl.gz`. The run took about 35 minutes (search 26 min with the fakes alongside, vetting 3 min).

## What's next

The remaining 8,568 stars of the sample (20.7-40 pc, `data/not_yet_searched.csv`) are queued as further
slices of ~400 in the hourly ledger.
