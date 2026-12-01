# Ultra-short-period planets around nearby orange and red dwarfs, slice 2 (clean negative)

**In plain words:** some planets orbit so close to their star that a "year" lasts less than a day. This run
took the next 400 nearest orange and red dwarf stars after slice 1 ([TTS-0021](../TTS-0021/)), 14 to 16.8
parsecs away (about 46 to 55 light years), and searched their TESS light curves for dips repeating every 0.2
to 1 day. **No new planet candidate.** Every strong signal was either already on NASA's lists or failed the
cheap vetting tests. The one known ultra-short-period planet in this slice, LHS 3844 b (11-hour orbit), was
found very strongly and passed every vetting test except "already known", so a planet like it would have been
kept. Re-checking slice 1's saved signals with today's tests turned up one signal that now passes every
cheap test, TIC 445501347 at 0.617 d; deep tests are queued (see below). Planted fake planets show the tests now keep about 7 in 10 of the small ultra-short-period planets the
search finds, against about 1 in 3 in slice 1 (which ran on older vetting rules).

Run 1 December 2026 by Claude (model `claude-opus-5-5`) for Derek, as an hourly search.

## What was searched

| | |
|---|---|
| Sample | Rows 501-900 of `../TTS-0021/data/tic_raw.csv` (TIC dwarfs, 2,600-5,200 K, radius < 0.9 solar, T mag < 13, closer than 40 pc, sorted by distance): 400 stars, 14.0-16.8 pc, 339 red M dwarfs and 61 orange K dwarfs (`data/sample.csv`, `scripts/pick.py`) |
| Searched | 371 stars with TESS-SPOC light curves; 29 have none in the archive and are recorded as `unmeasured` |
| Periods | 0.2-1.0 days (`pmin`/`pmax` are search arguments of `transit.periodic.search`; toolkit unchanged). The vetting step re-measures each peak and can settle on a whole-number multiple, so some rows below list periods above 1 day |
| Method | DIPLO 0.2.0 (the pinned toolkit), the recipe of `pipeline.search_star` with the period range above (`scripts/srch.py`); cheap vetting tests `calibration/periodic_gates_v7.yaml` (frozen, unchanged) via `pipeline.triage_star` (`scripts/triage.py`); signals per star from `pipeline.candidate_rows` and the cutoff from `pipeline.null_cutoffs`, identical for real and upside-down data (`scripts/analyse.py`) |
| Known-object lists | TOI and CTOI lists fetched 2026-12-01T07:17Z, SPOC TCEs and Planetary Systems table from the toolkit cache (`data/known_lists_fetched.json`); period ratios n/m up to 10 |

## What happened (numbers from `numbers.json`, `data/toi_recovery.csv`, `data/injections.json`)

1. **Noise baseline (upside-down run, same stars):** 133 upside-down peaks above score 12 were vetted. One
   passed every other test (TIC 369021290 at 0.219 d, score 12.22 on the all-data scale), below the frozen
   all-data cutoff of 14.86, so the frozen cutoffs (12.0 per season / 14.86 all data) stand.
2. **Above the cutoff:** 101 signals on 43 stars.
   - 20 signals on 13 stars match a TOI or a NASA (SPOC) detection, often at a whole-number multiple of the period.
   - 81 signals on 37 stars were new. **0 passed every cheap test.** First failures: too weak once measured
     properly (signal-to-noise below 7) 29, light not flat between dips 21, secondary eclipse 16, odd and even
     dips differ 12, one event dominates 2, one season only 1. Several stars give many signals at unrelated
     periods (TIC 394816687: 11; TIC 61085196: 8; TIC 283866910: 5), the mark of a spotted or pulsating star
     rather than a planet. TIC 28053247 and TIC 19976192 show dips of several percent and more (far too deep for a planet around these stars), failing the odd/even and one-event tests: star pairs or instrument jumps, not planets.
   - 5 new signals failed **only** the flatness test and are held as *unmeasured* under the standing rule for
     that test: TIC 65673065 (2.497 d, 388 ppm), TIC 351808240 (1.427 d, 4,240 ppm), TIC 394816687 (1.427 d,
     404 ppm), TIC 341787179 (0.984 d, 3,956 ppm) and TIC 241682179 (0.749 d, 45 ppm). Each star also has
     other signals at unrelated periods that fail several tests (two of them are on NASA's TCE lists at other
     periods), and their flatness values (6.7-28.6) are far above what a clean planet shows, so none looks
     like a planet missed by a hair. Not queued for deep tests.
3. **Known planets:** the slice holds one TESS planet with a period under 1 day, LHS 3844 b (TOI-136.01,
   0.4629 d), found at score 182 and passing every test except "already known". TOI-486.01 (1.74 d), TOI-540.01
   (1.24 d) and TOI-2013.01 (2.62 d), outside the period range, were still picked up at whole-number fractions
   or multiples and matched as known. TOI-186.01/.02 and TOI-256.01/.02 (3.8-35.6 d) were not found, as expected
   for a 0.2-1 d search.
4. **Fake planets (40 planted, 0.7-3 Earth radii, 0.2-1 d, `scripts/inject_run.py`):** found above the cutoff
   35/40 (95% range 74-95%), also passed every cheap test 29/40 (57-84%). By size: 0.7-1.25 Earth radii 19 of
   22 found, 17 kept; 1.25-2: 10 of 11 found, 8 kept; 2-3: 6 of 7 found, 4 kept. Kept fewest at the shortest
   periods (0.2-0.5 d: 16 of 26 kept, 0.5-1 d: 13 of 14). Test failures among found fakes: secondary eclipse 3,
   flatness 2, one season only 1.

## What a negative here means (and doesn't)

The search and tests together keep most small ultra-short-period planets around these stars (29 of 40 fakes,
57-84%), and the one real known planet would have been kept. Slice 1 kept 15 of 60 fakes (16-37%) on the older
v4 tests; the improvement comes from the flatness and spin-period fixes in `periodic_gates_v7`, and the two
ranges do not overlap. This negative therefore rules out most clean planets bigger than about Earth's size on
0.5-1 day orbits; at 0.2-0.5 days and above 2 Earth radii the sample of fakes is small (2 of 5 kept).

Per-star results are in the shared verdicts table, sample `usp-kmdwarfs-s2` (run ids
`2026-12-01_usp-kmdwarfs-s2_484651` real, `..._6663fd` upside-down, `..._2f1ce3` fake planets).

## Suggested test improvements

None. The secondary-eclipse test cost 3 of 35 found fakes (all at 0.2-0.5 d); with 3 events that is within
the range already logged for ultra-short periods, so no new item.

## Slice 1 re-checked with today's vetting tests

The ledger asked for slice 1's signals ([TTS-0021](../TTS-0021/), 500 nearest stars, vetted on 26 Nov with the
older `periodic_gates_v4`) to be re-vetted once the flatness and spin-period tests were fixed. This run re-vetted
**every** saved slice-1 search peak above score 12, real (523) and upside-down (415) alike, with today's toolkit
and `periodic_gates_v7` (`scripts/triage.py` on TTS-0021's saved search output, then
`scripts/analyse_slice1.py`; output in `data/slice1_v7/`). The search itself was not re-run.

- **Upside-down:** no upside-down signal passes the other tests, so the frozen cutoffs stand.
- **Known planets:** GJ 367 b and GJ 806 b, which the old flatness test would have rejected, now pass every test
  except "already known" (flatness 0.84 and 1.72 against a limit of 3).
- **New:** 403 new signals on 86 stars above the cutoff. **One now passes every cheap test: TIC 445501347 at
  0.6167 d** (14.8 hours), score 21.8, depth 341 ppm (about 0.8 Earth radii if it is on this star), 1.6-hour
  dips, signal-to-noise 9.0. The star is a red dwarf (3,230 K, 0.39 solar radii, T 9.5) 13.1 pc away. It is not
  a TOI, CTOI or SPOC TCE; NASA's full-frame detection reports were not checked (the MAST look-up timed out), so
  this run does not say NASA missed it. The same star also shows a deeper signal at 6.90 d that fails the
  one-event test (one dip dominates). It is an **Unconfirmed signal** until the deep tests run (pixel test,
  hold-out halves, LEO-Vetter, Gaia neighbours, literature, then TRICERATOPS); they are queued in the ledger.
- 11 signals on 10 stars fail only the flatness test and are held as unmeasured (`held_for_recheck_g1oot_only`
  in `data/slice1_v7/numbers.json`).
- The old verdict runs (`2026-11-26_usp-kmdwarfs-nearest500_398018`, `..._413402`) are marked superseded by the
  new ones (`2026-12-01_usp-kmdwarfs-nearest500_16854b` real, `..._00bafe` upside-down).

## Reproduce

```bash
cd work && cp ../searches/TTS-0122/data/sample.csv . && S=../searches/TTS-0122/scripts
python3 $S/prefetch2.py                                   # warm the light-curve cache (optional; downloads were the bottleneck)
for k in 0 1 2 3; do python3 $S/srch.py $k 4 & done; wait  # run/search_*.jsonl, run/search_inv_*.jsonl
python3 $S/triage.py run --floor 12
TT_MODEL=<model id> python3 $S/analyse.py run out [--record]
cp ../searches/TTS-0122/data/toi_in_sample.csv . && python3 $S/toi_recovery.py run out/toi_recovery.csv
for k in 0 1 2 3; do python3 $S/inject_run.py $k 4 10 2612 & done; wait
TT_MODEL=<model id> NUMBERS=out/numbers.json python3 $S/record_inject.py run out/injections.json [--record]
```
Light curves come through the toolkit's cache (`lccache`), not this folder. Raw search and vetting output is in
`data/*.jsonl.gz`. The whole run took about 30 minutes (search 23 min, most of it waiting on downloads).

## What's next

The remaining 9,361 stars of the sample (16.8-40 pc, `data/not_yet_searched.csv`) are queued as further
slices of ~400 in the hourly ledger.
