# Ultra-short-period planets around nearby orange and red dwarfs, slice 9 (no candidate; one held lead)

**In plain words:** no new planet candidate. Some planets orbit so close to their star that a "year" lasts
less than a day. This run took the next 400 nearest orange and red dwarf stars after slice 8
([TTS-0133](../TTS-0133/)), 25.9 to 27.1 parsecs away (about 85 to 88 light years), and searched their
TESS light curves for dips repeating every 0.2 to 1 day. No new signal passed every cheap vetting test. One
signal came close: an Earth-sized dip every 0.688 days on the red dwarf TIC 116759515 failed only the test
that checks the light is flat between dips, and only narrowly. That is not a pass, so it is held for a
re-check and queued for a closer look; it is an unconfirmed lead, not a candidate. The upside-down check
found nothing that passed the tests, so the normal frozen bar was used.

Run 2 December 2026 (UTC) by Claude (model `claude-opus-5-5`) for Derek, as an hourly search.

## What was searched

| | |
|---|---|
| Sample | The first 400 rows of `../TTS-0133/data/not_yet_searched.csv` (TIC dwarfs, 2,600-5,200 K, radius < 0.9 solar, T mag < 13, closer than 40 pc, sorted by distance) (`data/sample.csv`, `scripts/pick.py`); the remaining 6,568 are in `data/not_yet_searched.csv` |
| Searched | All 400 stars, real and upside-down; 372 have TESS-SPOC light curves, 28 have none in the archive and are recorded as `unmeasured` |
| Periods | 0.2-1.0 days (`pmin`/`pmax` are search arguments of `transit.periodic.search`; toolkit unchanged). The vetting step re-measures each peak and can settle on a whole-number multiple, so some rows list periods above 1 day |
| Method | DIPLO 0.2.0 (the pinned toolkit), the recipe of `pipeline.search_star` with the period range above (`scripts/srch.py`); cheap vetting tests `calibration/periodic_gates_v7.yaml` (frozen, unchanged) via `pipeline.triage_star` (`scripts/triage.py`); signals per star from `pipeline.candidate_rows` and the cutoff from `pipeline.null_cutoffs`, identical for real and upside-down data (`scripts/analyse.py`). Same scripts as TTS-0133, changed only in sample name, folder and the fake planets' seed (2919) |
| Known-object lists | TOI and CTOI lists fetched 2026-12-01T07:17Z, SPOC TCEs (file date 2026-11-26) and Planetary Systems table (2026-12-01T22:49Z) from the toolkit cache (`data/known_lists_fetched.json`); period ratios n/m up to 10 |
| Earlier work on these stars | All 400 are beyond 20 pc, so the 20-parsec census ([TTS-0070](../TTS-0070/)) did not include them; no earlier project search covered 0.2-1 day orbits on them |

Search 27 minutes on 4 cores (with the 40 fake planets planted alongside), vetting tests about 1 minute.

## What happened (numbers from `numbers.json`, `data/toi_recovery.csv`, `data/injections.json`)

1. **Noise baseline (upside-down run, same stars):** 97 upside-down peaks above score 12 were vetted; none passed
   every other test. So the frozen cutoffs stand (12.0 per-season, 14.86 all-data).
2. **Above the cutoff:** 43 signals on 21 stars.
   - 7 signals on 7 stars match a TOI or a NASA (SPOC) detection, including the confirmed planet TOI-912.01
     (4.68 d, outside the range: the search peaked at a fraction of its period and the vetting step settled on the true one).
   - 36 signals on 15 stars were new. None passed every cheap test. First failures: too weak once measured
     properly 14, odd and even dips differ 12, secondary eclipse 7, light not flat between dips 3.
     TIC 362125624 gives 12 of the 36, at periods that are round fractions of a day (0.75, 0.583, 2.333 d, ...)
     and all fail the odd/even test: a pattern in that star's data, not twelve planets.
   - **Failed only the flatness test (held for re-check):** 1 signal. TIC 116759515 (red dwarf, 3,400 K, 0.42 solar
     radii, T mag 10.6, 26 pc) shows a 445 ppm dip lasting 1.2 hours every 0.6884 days, score 19.6-20.3. At this
     star's size that is a planet about the size of Earth. It is not on any NASA list (TOI, CTOI or SPOC TCE), its
     upside-down light curve has no signal at that period, the star spins every 9.2 days (so the period is not its
     spin), and it passes every other cheap test. The flatness score is 3.1-3.6 against a limit of 3, a narrow
     fail. The analysis script follows the hunt's standing rule and files it as `unmeasured` ("held for re-check")
     in the verdicts table rather than as a fail. It is queued for a closer look (light curve by eye, NASA's
     full-frame report, literature, pixel and deeper tests). Until then it is a lead, not a candidate.
3. **Known planets:** none of the 3 TOIs on these stars has a period of 0.2-1 day, so this slice had no in-range
   planet to recover. TOI-912.01 (4.68 d, confirmed) was found, as above. TOI-5961.01 (1.62 d, confirmed) was also
   picked up by the search (score 17.6 at half its period, above the cutoff), but it ended up counted below the
   cutoff: the analysis groups repeat detections of one signal and keeps the one measured most clearly (by
   signal-to-noise), and that copy came from a weaker search peak (score 12.2, below the 14.86 all-data bar). It also
   fails the flatness test. TOI-7032.01 (17.7 d) is far outside the range.
4. **Fake planets (40 planted, 0.7-3 Earth radii, 0.2-1 d, `scripts/inject_run.py`, seed 2919):** 5 landed on
   stars with no light curve (not measured). Of the 35 measured, 29 were found above the cutoff (95% range 67-92%)
   and 25 also passed every cheap test (55-84%), in line with slice 8's 27 of 34 found and 22 passed at the same
   frozen bar. Test failures among found fakes: one season only 2, secondary eclipse 1, flatness 1.
   Three more were matched below the cutoff.

## What a negative here means (and doesn't)

The search and tests together keep about seven in ten small ultra-short-period planets around these stars
(25 of 35 fakes). The 28 stars without TESS-SPOC light curves were not searched at all. There was no known
planet in range to check the search against on these particular stars. No signal reached the deep tests, so
NASA's full-frame detection reports were not checked, and nothing here says NASA missed a signal.

Per-star results are in the shared verdicts table, sample `usp-kmdwarfs-s9` (run ids
`2026-12-02_usp-kmdwarfs-s9_1480ef` real, `..._b74c61` upside-down, `..._9fc819` fake planets).

## Suggested test improvements

- **Counting a signal whose clearest copy came from a weaker search peak (likely; no effect on any outcome here).**
  When one star gives several search peaks for the same dips, the analysis keeps the copy with the best
  signal-to-noise, then checks that copy's search score against the bar. In this run 3 real signals were filed below
  the bar although another copy of the same dips cleared it (TIC 262689575 = confirmed TOI-5961.01 1.6175 d, copy
  score 17.6 vs kept 12.2; TIC 345710962 2.087 d, a SPOC TCE, 52.9 vs 13.3; TIC 275251307 0.551 d, 13.6 vs 12.8),
  and 1 upside-down signal (TIC 347057452 2.157 d, 14.1 vs 13.8). None of the four passes every other test either
  way, so the cost on this run is zero both ways; what it changes is the known-planet count: confirmed TOI-5961.01 was found
  by the search but counted below the bar (1 star, so how often this happens is not yet measured). Source: `data/triage.jsonl.gz`,
  `data/triage_inv.jsonl.gz`.
- The flatness test's narrow fail on TIC 116759515 is **not** a suggestion (it would only rescue this run's own
  signal); it goes to the queue for follow-up instead. The confirmed TOI-5961.01 failing the flatness test adds one
  more count to the existing ledger line on short-period planets failing it.

## Reproduce

```bash
cd work && cp ../searches/TTS-0134/data/sample.csv . && S=../searches/TTS-0134/scripts
python3 $S/prefetch2.py                                   # warm the light-curve cache (optional)
for k in 0 1 2 3; do python3 $S/srch.py $k 4 & done; wait  # run/search_*.jsonl, run/search_inv_*.jsonl
python3 $S/triage.py run --floor 12
TT_MODEL=<model id> python3 $S/analyse.py run out [--record]
cp ../searches/TTS-0134/data/toi_in_sample.csv . && python3 $S/toi_recovery.py run out/toi_recovery.csv
for k in 0 1 2 3; do python3 $S/inject_run.py $k 4 10 2919 & done; wait
TT_MODEL=<model id> NUMBERS=out/numbers.json python3 $S/record_inject.py run out/injections.json [--record]
```
