# Ultra-short-period planets around nearby orange and red dwarfs, slice 6 (clean negative)

**In plain words:** no new planet candidate. Some planets orbit so close to their star that a "year" lasts
less than a day. This run took the next 400 nearest orange and red dwarf stars after slice 5
([TTS-0127](../TTS-0127/)), 22.3 to 23.6 parsecs away (about 73 to 77 light years), and searched their
TESS light curves for dips repeating every 0.2 to 1 day. No new signal passed the cheap vetting tests. The one
known ultra-short-period planet on these stars (TOI-6008.01, 0.857 d) was found and matched to NASA's lists.
One spotted star's flipped light curve produced a strong false signal that passed every test, which raised
this slice's bar and lowered its sensitivity (details below).

Run 1 December 2026 by Claude (model `claude-opus-5-5`) for Derek, as an hourly search.

## What was searched

| | |
|---|---|
| Sample | The first 400 rows of `../TTS-0127/data/not_yet_searched.csv` (TIC dwarfs, 2,600-5,200 K, radius < 0.9 solar, T mag < 13, closer than 40 pc, sorted by distance) (`data/sample.csv`, `scripts/pick.py`) |
| Searched | All 400 stars, real and upside-down; 346 have TESS-SPOC light curves, 54 have none in the archive and are recorded as `unmeasured` |
| Periods | 0.2-1.0 days (`pmin`/`pmax` are search arguments of `transit.periodic.search`; toolkit unchanged). The vetting step re-measures each peak and can settle on a whole-number multiple, so some rows list periods above 1 day |
| Method | DIPLO 0.2.0 (the pinned toolkit), the recipe of `pipeline.search_star` with the period range above (`scripts/srch.py`); cheap vetting tests `calibration/periodic_gates_v7.yaml` (frozen, unchanged) via `pipeline.triage_star` (`scripts/triage.py`); signals per star from `pipeline.candidate_rows` and the cutoff from `pipeline.null_cutoffs`, identical for real and upside-down data (`scripts/analyse.py`) |
| Known-object lists | TOI and CTOI lists fetched 2026-12-01T07:17Z, SPOC TCEs (file date 2026-11-26) and Planetary Systems table (2026-11-30) from the toolkit cache (`data/known_lists_fetched.json`); period ratios n/m up to 10 |
| Earlier work on these stars | All 400 are beyond 20 pc, so the 20-parsec census ([TTS-0070](../TTS-0070/)) did not include them; no earlier project search covered 0.2-1 day orbits on them |

## What happened (numbers from `numbers.json`, `data/toi_recovery.csv`, `data/injections.json`)

1. **Noise baseline (upside-down run, same stars):** 127 upside-down peaks above score 12 were vetted. One
   passed every other test: TIC 167308252 at 0.549 d, score 70.8 (all-data mode). The real light curve of the
   same star has a strong 0.575 d signal already listed by NASA (SPOC TCE) that fails the spin test, so the
   star is a spotted, fast-spinning red dwarf, and the flipped spot wave looks like a dip a few percent off the
   measured spin period. Following the rule (the cutoff comes from the upside-down run and is never loosened),
   this slice's all-data cutoff rose from the frozen 14.86 to 70.8; the per-season cutoff stays 12.0. The
   upside-down signal is recorded as a null survivor in the verdicts table.
2. **Above the cutoff:** 43 signals on 17 stars.
   - 18 signals on 11 stars match a TOI or a NASA (SPOC) detection.
   - 25 signals on 11 stars were new. None passed every cheap test. First failures: too weak once measured
     properly 9, light not flat between dips 5, depth not consistent between halves of the data 4, odd and even
     dips differ 3, secondary eclipse 3, carried by a single dip 1. One star, TIC 348839788, gives 5 of the 25.
     No signal failed only the flatness test, so none is held for re-checking.
   - **Check against the frozen cutoff:** with the normal cutoffs (12.0 / 14.86) instead of the raised one, the
     only real signals that pass every quality test are the four known TOIs (TOI-177.01, TOI-1450.01,
     TOI-2134.01 and TOI-6008.01). So the raised bar hides no new signal here.
3. **Known planets:** TOI-6008.01 (0.857 d, score 43.2), the only TOI with a period inside the search range, was
   found above the cutoff. The other ten TOIs on these stars (2.0 to 95.9 d) are outside the range.
4. **Fake planets (40 planted, 0.7-3 Earth radii, 0.2-1 d, `scripts/inject_run.py`, seed 2716):** 1 landed on a
   star with no light curve (not measured). Of the 39 measured, with this slice's raised cutoff, 29 were found
   (95% range 59-85%) and 20 also passed every cheap test (36-66%). With the normal frozen cutoffs the same fakes
   give 33 found (70-93%) and 24 passed (46-75%), in line with slice 5's 26 of 35 (58-86%). The four extra
   losses are all-data-mode detections scoring 17-56, below the raised bar.

## What a negative here means (and doesn't)

The search and tests together keep about half (raised bar) to about two in three (normal bar) of small
ultra-short-period planets around these stars, and the one known planet in range was found. The 54 stars
without TESS-SPOC light curves were not searched at all. No signal reached the deep tests, so NASA's
full-frame detection reports were not checked, and nothing here says NASA missed a signal.

Per-star results are in the shared verdicts table, sample `usp-kmdwarfs-s6` (run ids
`2026-12-01_usp-kmdwarfs-s6_5be93f` real, `..._bf6c70` upside-down, `..._6796ad` fake planets).

## Suggested test improvements

- **Spin test (G1_rot) misses a spot wave a few percent off the measured spin period (hunch).** Evidence: in
  this run 1 of 127 upside-down signals (TIC 167308252, 0.549 d vs the star's 0.575 d spin signal, about 4.5%
  apart) passed every cheap test; it raised the slice's all-data cutoff from 14.86 to 70.8 and cost 4 of 39
  fakes (33 found at the frozen bar vs 29 at the raised one). Cost of a fix not measured here: widening the spin
  window could also reject real planets near a star's spin period. One star only, so a hunch; added to the
  existing ledger finding on G1_rot missing spin-period signals (TIC 389922871, TTS-0085).

## Reproduce

```bash
cd work && cp ../searches/TTS-0129/data/sample.csv . && S=../searches/TTS-0129/scripts
python3 $S/prefetch2.py                                   # warm the light-curve cache (optional)
for k in 0 1 2 3; do python3 $S/srch.py $k 4 & done; wait  # run/search_*.jsonl, run/search_inv_*.jsonl
python3 $S/triage.py run --floor 12
TT_MODEL=<model id> python3 $S/analyse.py run out [--record]
cp ../searches/TTS-0129/data/toi_in_sample.csv . && python3 $S/toi_recovery.py run out/toi_recovery.csv
for k in 0 1 2 3; do python3 $S/inject_run.py $k 4 10 2716 & done; wait
TT_MODEL=<model id> NUMBERS=out/numbers.json python3 $S/record_inject.py run out/injections.json [--record]
```
Light curves come through the toolkit's cache (`lccache`), not this folder. Raw search and vetting output is in
`data/*.jsonl.gz`. The run took about 50 minutes (download 4 min, search 32 min with the fakes alongside,
vetting 10 min). No slow-worker helper was needed.

## What's next

The remaining 7,768 stars of the sample (`data/not_yet_searched.csv`) are queued as further slices of ~400 in
the hourly ledger.
