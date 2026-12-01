# Ultra-short-period planets around nearby orange and red dwarfs, slice 7 (clean negative)

**In plain words:** no new planet candidate. Some planets orbit so close to their star that a "year" lasts
less than a day. This run took the next 400 nearest orange and red dwarf stars after slice 6
([TTS-0129](../TTS-0129/)), 23.6 to 24.8 parsecs away (about 77 to 81 light years), and searched their
TESS light curves for dips repeating every 0.2 to 1 day. No new signal passed the cheap vetting tests. None of
the twelve known TOIs on these stars has a period inside the search range, so there was no known planet to
recover here; two known TOIs just outside it (1.5 and 1.9 days) were picked up anyway. The upside-down check
found nothing that passed the tests, so the normal frozen bar was used.

Run 1 December 2026 by Claude (model `claude-opus-5-5`) for Derek, as an hourly search.

## What was searched

| | |
|---|---|
| Sample | The first 400 rows of `../TTS-0129/data/not_yet_searched.csv` (TIC dwarfs, 2,600-5,200 K, radius < 0.9 solar, T mag < 13, closer than 40 pc, sorted by distance) (`data/sample.csv`, `scripts/pick.py`) |
| Searched | All 400 stars, real and upside-down; 363 have TESS-SPOC light curves, 37 have none in the archive and are recorded as `unmeasured` |
| Periods | 0.2-1.0 days (`pmin`/`pmax` are search arguments of `transit.periodic.search`; toolkit unchanged). The vetting step re-measures each peak and can settle on a whole-number multiple, so some rows list periods above 1 day |
| Method | DIPLO 0.2.0 (the pinned toolkit), the recipe of `pipeline.search_star` with the period range above (`scripts/srch.py`); cheap vetting tests `calibration/periodic_gates_v7.yaml` (frozen, unchanged) via `pipeline.triage_star` (`scripts/triage.py`); signals per star from `pipeline.candidate_rows` and the cutoff from `pipeline.null_cutoffs`, identical for real and upside-down data (`scripts/analyse.py`). Same scripts as TTS-0129, changed only in sample name, folder and the fake planets' seed (2717) |
| Known-object lists | TOI and CTOI lists fetched 2026-12-01T07:17Z, SPOC TCEs (file date 2026-11-26) and Planetary Systems table (2026-12-01T22:49Z) from the toolkit cache (`data/known_lists_fetched.json`); period ratios n/m up to 10 |
| Earlier work on these stars | All 400 are beyond 20 pc, so the 20-parsec census ([TTS-0070](../TTS-0070/)) did not include them; no earlier project search covered 0.2-1 day orbits on them |

One search worker fell behind, so a helper searched the end of its list in reverse (as in TTS-0126); where both
searched a star, the real and upside-down results were taken from the same worker, so every star appears once
in `data/search.jsonl.gz` and `data/search_inv.jsonl.gz`.

## What happened (numbers from `numbers.json`, `data/toi_recovery.csv`, `data/injections.json`)

1. **Noise baseline (upside-down run, same stars):** 87 upside-down peaks above score 12 were vetted; none passed
   every other test. So the frozen cutoffs stand (12.0 per-season, 14.86 all-data).
2. **Above the cutoff:** 38 signals on 20 stars.
   - 9 signals on 9 stars match a TOI or a NASA (SPOC) detection.
   - 29 signals on 14 stars were new. None passed every cheap test. First failures: too weak once measured
     properly 16, light not flat between dips 6, odd and even dips differ 3, secondary eclipse 2, carried by a
     single dip 2. TIC 162846340 gives 6 of the 29 (periods 1-3.6 d; 4,000-14,000 ppm deep, fails the single-dip,
     odd/even and strength tests: far too deep for a small planet; most likely star activity or a binary star).
   - **Failed only the flatness test:** 5 signals, all on one red dwarf, TIC 431422746 (0.25, 0.30, 0.45, 0.55
     and 0.60 d). Five unrelated periods on one star is the mark of a spotted or flickering star, and its
     upside-down light curve gives signals at the same 0.248 and 0.546 d periods with similar strength, so these
     are the star's own wiggles, not dips. Since v7 already carries the flatness fix, they are recorded as plain
     fails, not held for re-check (as in TTS-0127).
3. **Known planets:** none of the 12 TOIs on these stars has a period of 0.2-1 day (they run 1.02 to 51.9 d), so
   this slice had no in-range planet to recover. TOI-1468.02 (1.881 d, score 28.3) and TOI-5507.01 (1.507 d, 16.5)
   were found anyway at their own periods; TOI-1028.01 (1.016 d, a false positive) stayed below the cutoff.
4. **Fake planets (40 planted, 0.7-3 Earth radii, 0.2-1 d, `scripts/inject_run.py`, seed 2717):** 2 landed on
   stars with no light curve (not measured). Of the 38 measured, 33 were found above the cutoff (95% range 73-94%)
   and 24 also passed every cheap test (47-77%), in line with slice 6's 33 of 39 found and 24 passed at the same
   frozen bar. Test failures among found fakes: secondary eclipse 4, one season only 3, flatness 1, single dip 1.
   Four more were matched below the cutoff.

## What a negative here means (and doesn't)

The search and tests together keep about two in three small ultra-short-period planets around these stars
(24 of 38 fakes). The 37 stars without TESS-SPOC light curves were not searched at all. There was no known
planet in range to check the search against on these particular stars. No signal reached the deep tests, so
NASA's full-frame detection reports were not checked, and nothing here says NASA missed a signal.

Per-star results are in the shared verdicts table, sample `usp-kmdwarfs-s7` (run ids
`2026-12-01_usp-kmdwarfs-s7_4244e1` real, `..._3394c1` upside-down, `..._5378ad` fake planets).

## Suggested test improvements

- **Secondary-eclipse test (G1_sec) rejects some planted ultra-short-period planets (likely).** Evidence: 4 of
  33 found fakes in this run failed it first (12%, 95% range 5-28%; `data/injections.json`), all at 0.28-0.51 d
  and three of them 2.5-2.9 Earth radii. Earlier slices of this hunt lost 4 (slice 1), 3 and 2 found fakes to the
  same test, each small on its own; together they point the same way. Cost of loosening it, from this run: 2 new
  real signals (TIC 214517415 at 1.000 d and TIC 55497266 at 0.668 d) fail it first and would go on to the next
  test; no upside-down signal is held back only by it. Added to the existing ledger finding for USP slice 1.

## Reproduce

```bash
cd work && cp ../searches/TTS-0132/data/sample.csv . && S=../searches/TTS-0132/scripts
python3 $S/prefetch2.py                                   # warm the light-curve cache (optional)
for k in 0 1 2 3; do python3 $S/srch.py $k 4 & done; wait  # run/search_*.jsonl, run/search_inv_*.jsonl
python3 $S/triage.py run --floor 12
TT_MODEL=<model id> python3 $S/analyse.py run out [--record]
cp ../searches/TTS-0132/data/toi_in_sample.csv . && python3 $S/toi_recovery.py run out/toi_recovery.csv
for k in 0 1 2 3; do python3 $S/inject_run.py $k 4 10 2717 & done; wait
TT_MODEL=<model id> NUMBERS=out/numbers.json python3 $S/record_inject.py run out/injections.json [--record]
```
