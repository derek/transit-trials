# Ultra-short-period planets around nearby orange and red dwarfs, slice 8 (clean negative)

**In plain words:** no new planet candidate. Some planets orbit so close to their star that a "year" lasts
less than a day. This run took the next 400 nearest orange and red dwarf stars after slice 7
([TTS-0132](../TTS-0132/)), 24.8 to 25.9 parsecs away (about 81 to 85 light years), and searched their
TESS light curves for dips repeating every 0.2 to 1 day. No new signal passed the cheap vetting tests. None of
the seven known TOIs on these stars has a period inside the search range, so there was no known planet to
recover here; three known planets and candidates just outside it (1.40, 1.73 and 2.33 days) were picked up anyway.
The upside-down check found nothing that passed the tests, so the normal frozen bar was used.

Run 2 December 2026 (UTC) by Claude (model `claude-opus-5-5`) for Derek, as an hourly search.

## What was searched

| | |
|---|---|
| Sample | The first 400 rows of `../TTS-0132/data/not_yet_searched.csv` (TIC dwarfs, 2,600-5,200 K, radius < 0.9 solar, T mag < 13, closer than 40 pc, sorted by distance) (`data/sample.csv`, `scripts/pick.py`); the remaining 6,968 are in `data/not_yet_searched.csv` |
| Searched | All 400 stars, real and upside-down; 373 have TESS-SPOC light curves, 27 have none in the archive and are recorded as `unmeasured` |
| Periods | 0.2-1.0 days (`pmin`/`pmax` are search arguments of `transit.periodic.search`; toolkit unchanged). The vetting step re-measures each peak and can settle on a whole-number multiple, so some rows list periods above 1 day |
| Method | DIPLO 0.2.0 (the pinned toolkit), the recipe of `pipeline.search_star` with the period range above (`scripts/srch.py`); cheap vetting tests `calibration/periodic_gates_v7.yaml` (frozen, unchanged) via `pipeline.triage_star` (`scripts/triage.py`); signals per star from `pipeline.candidate_rows` and the cutoff from `pipeline.null_cutoffs`, identical for real and upside-down data (`scripts/analyse.py`). Same scripts as TTS-0132, changed only in sample name, folder and the fake planets' seed (2818) |
| Known-object lists | TOI and CTOI lists fetched 2026-12-01T07:17Z, SPOC TCEs (file date 2026-11-26) and Planetary Systems table (2026-12-01T22:49Z) from the toolkit cache (`data/known_lists_fetched.json`); period ratios n/m up to 10 |
| Earlier work on these stars | All 400 are beyond 20 pc, so the 20-parsec census ([TTS-0070](../TTS-0070/)) did not include them; no earlier project search covered 0.2-1 day orbits on them |

The four search workers kept pace with each other this time, so no helper was needed: search 28 minutes (with the
40 fake planets planted alongside), vetting tests 5 minutes on 4 cores.

## What happened (numbers from `numbers.json`, `data/toi_recovery.csv`, `data/injections.json`)

1. **Noise baseline (upside-down run, same stars):** 99 upside-down peaks above score 12 were vetted; none passed
   every other test. So the frozen cutoffs stand (12.0 per-season, 14.86 all-data).
2. **Above the cutoff:** 41 signals on 24 stars.
   - 11 signals on 8 stars match a TOI or a NASA (SPOC) detection.
   - 30 signals on 18 stars were new. None passed every cheap test. First failures: too weak once measured
     properly 15, light not flat between dips 6, secondary eclipse 6, carried by a single dip 2, odd and even
     dips differ 1. TIC 125986810 gives 5 of the 30 (0.81-1.15 d, 1,600-2,600 ppm, mostly too weak once
     measured: one noisy star rather than five planets).
   - **Failed only the flatness test:** 2 signals on 2 stars, both stars whose light wobbles strongly between
     dips. TIC 437707246 (a bright orange dwarf spinning every 9.8 days) gives three different periods (0.48, 0.73
     and 0.97 d, plus copies), all with very wavy light between the dips; its 0.73 d signal is the flatness-only one.
     TIC 21580797 (a small red dwarf) gives six different periods between 0.39 and 1.34 d, and its upside-down light curve
     gives a 0.575 d signal next to the real 0.576 d one. Many unrelated periods on one star is the mark of a
     spotted or flickering star, not of planets. The analysis script follows the hunt's standing rule and files
     these two as `unmeasured` ("held for re-check") in the verdicts table rather than as fails, as earlier
     slices did; nothing here suggests a planet.
3. **Known planets:** none of the 7 TOIs on these stars has a period of 0.2-1 day (they run 1.40 to 718 d), so
   this slice had no in-range planet to recover. Three were found anyway: TOI-134.01 (1.40 d, a confirmed planet,
   score 20.1), TOI-5974.01 (1.73 d, 32.2) and TOI-771.01 (2.33 d, a confirmed planet: the search peaked at a
   fifth of its period, 0.465 d, and the vetting step settled on the true 2.33 d; `numbers.json` known_detail).
   The three long-period candidates (TOI-4328.01, 4353.01, 6981.01) and TOI-1080.01 (3.97 d) are far outside the range.
4. **Fake planets (40 planted, 0.7-3 Earth radii, 0.2-1 d, `scripts/inject_run.py`, seed 2818):** 6 landed on
   stars with no light curve (not measured). Of the 34 measured, 27 were found above the cutoff (95% range 63-90%)
   and 22 also passed every cheap test (48-79%), in line with slice 7's 33 of 38 found and 24 passed at the same
   frozen bar. Test failures among found fakes: flatness 2, secondary eclipse 1, one season only 1, odd/even 1.
   Three more were matched below the cutoff.

## What a negative here means (and doesn't)

The search and tests together keep about two in three small ultra-short-period planets around these stars
(22 of 34 fakes). The 27 stars without TESS-SPOC light curves were not searched at all. There was no known
planet in range to check the search against on these particular stars. No signal reached the deep tests, so
NASA's full-frame detection reports were not checked, and nothing here says NASA missed a signal.

Per-star results are in the shared verdicts table, sample `usp-kmdwarfs-s8` (run ids
`2026-12-02_usp-kmdwarfs-s8_4c97aa` real, `..._9feb7d` upside-down, `..._2686ce` fake planets).

## Suggested test improvements

None. The five found fakes that failed a test were spread over four different tests (flatness 2, secondary eclipse,
one season only, odd/even 1 each; `data/injections.json`), too few on any one test to say more than earlier slices.
The secondary-eclipse loss tracked in the ledger since slice 1 gets one more fake here (1 of 27 found, 4%, 95%
range 1-18%); that count is added to the existing ledger line.

## Reproduce

```bash
cd work && cp ../searches/TTS-0133/data/sample.csv . && S=../searches/TTS-0133/scripts
python3 $S/prefetch2.py                                   # warm the light-curve cache (optional)
for k in 0 1 2 3; do python3 $S/srch.py $k 4 & done; wait  # run/search_*.jsonl, run/search_inv_*.jsonl
python3 $S/triage.py run --floor 12
TT_MODEL=<model id> python3 $S/analyse.py run out [--record]
cp ../searches/TTS-0133/data/toi_in_sample.csv . && python3 $S/toi_recovery.py run out/toi_recovery.csv
for k in 0 1 2 3; do python3 $S/inject_run.py $k 4 10 2818 & done; wait
TT_MODEL=<model id> NUMBERS=out/numbers.json python3 $S/record_inject.py run out/injections.json [--record]
```
