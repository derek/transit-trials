# Ultra-short-period planets around nearby orange and red dwarfs, slice 3 (clean negative)

**In plain words:** no new planet candidate. Some planets orbit so close to their star that a "year" lasts
less than a day. This run took the next 400 nearest orange and red dwarf stars after slice 2
([TTS-0122](../TTS-0122/)), 16.8 to 19.0 parsecs away (about 55 to 62 light years), and searched their TESS
light curves for dips repeating every 0.2 to 1 day. One faint signal passed every cheap vetting test, a
181 ppm dip every 6.0 hours on TIC 333680372, but LEO-Vetter, a published set of checks, flags it as a false
alarm: too weak and too uneven from dip to dip to stand out from noise. So it is **ruled out**. The one known
ultra-short-period planet in the slice, TOI-4527.01 (9.6-hour orbit), was found and matched to NASA's lists.

Run 1 December 2026 by Claude (model `claude-opus-5-5`) for Derek, as an hourly search.

## What was searched

| | |
|---|---|
| Sample | The first 400 rows of `../TTS-0122/data/not_yet_searched.csv` (TIC dwarfs, 2,600-5,200 K, radius < 0.9 solar, T mag < 13, closer than 40 pc, sorted by distance): 16.8-19.0 pc, 330 red M dwarfs and 70 orange K dwarfs (`data/sample.csv`, `scripts/pick.py`) |
| Searched | 393 stars, real and upside-down; 360 have TESS-SPOC light curves, 33 have none in the archive and are recorded as `unmeasured`. The last 7 stars were not reached in the time box (one search worker was slow) and go back to the front of `data/not_yet_searched.csv` |
| Periods | 0.2-1.0 days (`pmin`/`pmax` are search arguments of `transit.periodic.search`; toolkit unchanged). The vetting step re-measures each peak and can settle on a whole-number multiple, so some rows list periods above 1 day |
| Method | DIPLO 0.2.0 (the pinned toolkit), the recipe of `pipeline.search_star` with the period range above (`scripts/srch.py`); cheap vetting tests `calibration/periodic_gates_v7.yaml` (frozen, unchanged) via `pipeline.triage_star` (`scripts/triage.py`); signals per star from `pipeline.candidate_rows` and the cutoff from `pipeline.null_cutoffs`, identical for real and upside-down data (`scripts/analyse.py`) |
| Known-object lists | TOI and CTOI lists fetched 2026-12-01T07:17Z, SPOC TCEs (file date 2026-11-26) and Planetary Systems table (2026-11-30) from the toolkit cache (`data/known_lists_fetched.json`); period ratios n/m up to 10 |
| Earlier work on these stars | All 400 were searched in the 20-parsec census ([TTS-0070](../TTS-0070/), sample `nearby-20pc-census`) with the toolkit default periods, which start at 0.5 days; this run covers 0.2-0.5 days for the first time and re-checks 0.5-1 day with today's tests |

## What happened (numbers from `numbers.json`, `data/toi_recovery.csv`, `data/injections.json`, `data/leo_333680372.json`)

1. **Noise baseline (upside-down run, same stars):** 107 upside-down peaks above score 12 were vetted. One
   passed every other test (TIC 293117088 at 0.814 d, score 12.25 on the all-data scale), below the frozen
   all-data cutoff of 14.86, so the frozen cutoffs (12.0 per season / 14.86 all data) stand.
2. **Above the cutoff:** 34 signals on 20 stars.
   - 15 signals on 11 stars match a TOI or a NASA (SPOC) detection, often at a whole-number multiple of the period.
   - 19 signals on 11 stars were new. First failures: odd and even dips differ 9, light not flat between dips 4,
     secondary eclipse 3, too weak once measured properly 2. TIC 177122224 alone gives 7 signals at unrelated
     periods, the mark of a spotted, active star. TIC 326198086 shows a 2.3% dip at 0.6875 d that fails the
     odd/even test: a pair of stars eclipsing each other, not a planet. No signal failed only the flatness test.
   - **One new signal passed every cheap test: TIC 333680372 at 0.24841 d** (6.0 hours), score 12.70 per season
     (cutoff 12.0), depth 181 ppm (about 0.8 Earth radii on this 0.47-solar-radius, 3,440 K red dwarf, T 9.3,
     16.8 pc), 1.2-hour dips, signal-to-noise 9.3, 161 dips. It is not a TOI, CTOI or SPOC TCE.
3. **Deep test on that signal:** LEO-Vetter (run as in `pipeline.deep_periodic`, `scripts/leo_only.py`) sets its
   false-alarm flag: the combined signal strength (MES 7.67) and its dip-to-dip consistency (CHI 5.57) are both
   below LEO-Vetter's limit of 7.8 for a real signal. The signal is **ruled out** as noise. This is the same
   pattern as the earlier sub-day signals TIC 445501347 ([TTS-0123](../TTS-0123/)) and TIC 55525364
   ([TTS-0115](../TTS-0115/)). The hold-out, pixel and Gaia tests were not run (one failed test is enough).
   NASA's full-frame detection reports were not checked, so nothing here says NASA missed a signal.
4. **Known planets:** TOI-4527.01 (0.3994 d, a confirmed planet) was found at score 41.6 and matched as known.
   TOI-1640.01 (1.95 d), outside the period range, was also picked up (79.5). The other four TOIs on these stars
   (2.2-6.3 d) were not found, as expected for a 0.2-1 d search.
5. **Fake planets (40 planted, 0.7-3 Earth radii, 0.2-1 d, `scripts/inject_run.py`):** 6 landed on stars with no
   light curve (not measured). Of the 34 measured, 30 were found above the cutoff (95% range 73-95%) and 22 also
   passed every cheap test (48-79%), in line with slice 2's 29 of 40 (57-84%). Test failures among found fakes:
   one season only 3, flatness 3, secondary eclipse 2. Two more were found below the cutoff.

## What a negative here means (and doesn't)

The search and tests together keep about two in three small ultra-short-period planets around these stars, and
the known planet in range was found. A negative rules out most clean planets bigger than about Earth's size on
0.2-1 day orbits around the 360 stars with light curves. The 33 stars without TESS-SPOC light curves were not
searched at all.

Per-star results are in the shared verdicts table, sample `usp-kmdwarfs-s3` (run ids
`2026-12-01_usp-kmdwarfs-s3_860b34` real, `..._e45209` upside-down, `..._e7780d` fake planets, `..._2a6733`
LEO-Vetter on TIC 333680372).

## Suggested test improvements

None. Fakes lost to the one-season test (3) and the flatness test (3) are small counts, inside the ranges
already logged for these gates; the LEO-Vetter call on TIC 333680372 repeats a known pattern (the cheap tests
let through faint sub-day signals that LEO-Vetter then flags), already noted for earlier sub-day signals.

## Reproduce

```bash
cd work && cp ../searches/TTS-0124/data/sample.csv . && S=../searches/TTS-0124/scripts
python3 $S/prefetch2.py                                   # warm the light-curve cache (optional)
for k in 0 1 2 3; do python3 $S/srch.py $k 4 & done; wait  # run/search_*.jsonl, run/search_inv_*.jsonl
python3 $S/triage.py run --floor 12
TT_MODEL=<model id> python3 $S/analyse.py run out [--record]
cp ../searches/TTS-0124/data/toi_in_sample.csv . && python3 $S/toi_recovery.py run out/toi_recovery.csv
for k in 0 1 2 3; do python3 $S/inject_run.py $k 4 10 2613 & done; wait
TT_MODEL=<model id> NUMBERS=out/numbers.json python3 $S/record_inject.py run out/injections.json [--record]
python3 $S/leo_only.py 333680372 0.24841008059799652 run/triage.jsonl
```
Light curves come through the toolkit's cache (`lccache`), not this folder. Raw search and vetting output is in
`data/*.jsonl.gz`. The run took about 35 minutes (search 27 min with the fakes alongside, vetting 1 min).

## What's next

The remaining 8,968 stars of the sample (the 7 not reached, then 19.0-40 pc, `data/not_yet_searched.csv`) are
queued as further slices of ~400 in the hourly ledger.
