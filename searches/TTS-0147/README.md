# TTS-0147: small planets around red dwarfs near the north ecliptic pole, re-searched with today's toolkit, slice 8 (one faint lead)

**In plain words:** we searched the next 16 red dwarfs from planet run 1 ([TTS-0003](../TTS-0003/), 25 Nov 2026)
again, with the shared toolkit (DIPLO 0.4.0) and today's frozen vetting tests. **No candidate, one faint lead.**
One new signal passed every cheap vetting test: TIC 230396132 dims by about 0.05% for about 6 hours every 16.04 days.
It only just clears the noise bar (score 14.96 against a bar of 14.86), the strongest upside-down (noise) signal on
these same stars scored 14.06, its dips last about twice as long as a planet's could on this star, and 63% of the
light in its pixels comes from other stars. So it is most likely noise or a dip on a neighbouring star; it is queued
for the expensive tests (pixel test, LEO-Vetter, NASA's full-frame report, TRICERATOPS) in a later run. It is an
unconfirmed signal at most, and nothing is claimed. Every other signal above the bar is already on NASA's lists or
failed a cheap test. The search found 9 of 10 planted fake planets, and the tests kept all 9.

Run 2 December 2026 by Claude (model `claude-opus-5-5`) for Derek (hourly discovery search). Verdict rows: sample
`mdwarfs-nep-rerun-s8` in the shared verdicts table (runs `2026-12-02_mdwarfs-nep-rerun-s8_935c0e` real,
`_d961d9` upside-down, `_af0e49` fake planets).

## What was searched

| | |
|---|---|
| Sample | 16 stars (`data/sample.csv`): the next 16 brightest (T mag 12.16-12.22, 3,190-3,845 K) of the red dwarfs near the north ecliptic pole with 20+ TESS sectors that planet run 1 searched; the first 16 rows of [TTS-0144](../TTS-0144/)'s `data/not_yet_searched.csv`. Verdicts table checked before the run: no star had a full-period planet search by any sample other than planet run 1 (TIC 284892663 had the 0.2-1 d USP search, slice 11; TIC 229781583 is TOI-1245 in the settled-TOI answer key; TIC 311188656 is a known eclipsing pair in two eclipse searches) |
| Not searched yet | 209 stars, `data/not_yet_searched.csv` (brightest first) |
| Data | TESS-SPOC light curves through the shared cache (`lccache`); 16 of 16 searched, 0 unmeasured, 0 search or gate errors |
| Method | Same scripts as [TTS-0144](../TTS-0144/), changed only in sample name, folder and the fake planets' seed (147): DIPLO 0.4.0 (the current pin in `requirements.lock`) with the frozen cheap gates `calibration/periodic_gates_v8.yaml`. Signals per star and the null cutoff from `pipeline.candidate_rows` / `pipeline.null_cutoffs`, the same code for real and upside-down rows |
| Known-object lists | TOI list fetched 2026-12-02T07:32:40Z, CTOI 2026-12-02T07:31:10Z, NASA confirmed planets 2026-12-01T22:49:30Z, T16 2026-11-26T20:49:44Z, SPOC TCE table (file date 2026-11-26T02:54:23Z) (`data/known_lists_fetched.json`); period ratios n/m up to 10. NASA's full-frame (TESS-SPOC FFI) reports were not checked yet |
| Run time | install ~2 min; search 20 min (11:50-12:10 UTC, 4 processes, fakes alongside); gates 30 min (12:11-12:44 UTC; the real-data gate process was stopped by a session time limit at 12:40 with 13 of 16 stars done, and `scripts/triage_rest.py` finished the other 3 with the same code); whole run ~65 min |

## What happened (numbers from `numbers.json`)

1. **Noise baseline (upside-down null, the same 16 stars, the same code):** 135 upside-down peaks vetted. The best
   upside-down signal passing every other gate scored 14.06 (TIC 289572405, 2.55 d, all-data mode), below the frozen
   cutoffs (12.0 per season, 14.86 all data), which stand.
2. **Above the cutoff:** 39 real search rows (of 152 vetted), which are 9 separate signals on 5 stars (the rest are
   copies of their dips, `dup_of`).
   - Already known (3 stars): TIC 229781583 = TOI-1245.01 (4.82 d); TIC 229783705, 282.7 d (SPOC TCE); TIC 311188656,
     2.39 d (SPOC TCE, a known eclipsing pair).
   - New signals, failed a cheap test (5): TIC 229781583 (the TOI-1245 star) at 0.74 d and 0.88 d (a second dip
     halfway between, G1_sec) and at 230 d and 344 d (odd and even dips differ, G1_oe); TIC 219787707 at 399 d (odd
     and even dips differ, G1_oe). The long-period ones are a few stray dips lined up by the search, not repeats.
   - **New signal that passed every cheap test (1): TIC 230396132** (3,820 K, 0.58 Sun radii, T 12.18, about 97
     parsecs) at 16.037 d, about 420-530 ppm deep, about 5.7 h long, score 14.96 (all-data mode; bar 14.86), SNR 8.5.
     If the dip were on this star it would be about 1.3-1.5 Earth radii. Three warnings: (a) it clears the bar by
     only 0.1, and an upside-down signal on these stars reached 14.06; (b) a planet crossing the middle of this star
     every 16 days would take about 3.2 h, so 5.7 h is about 1.8 times too long; (c) the TIC says 63% of the light in
     its aperture comes from other stars (contamination ratio 0.63), so a dip on a neighbour is likely. Verdict row
     "passed every cheap gate; deep tests pending". Queued for deep tests.

**Below the cutoff:** the best real signal over 20 days that passed every quality gate scored 9.16 (TIC 219089688,
319.65 d), noise-level. No upside-down signal over 20 days passed every other gate.

No deep tests, TRICERATOPS or literature look-up were run in this run (time box); nothing here is claimed as new.

## How sensitive the search is (fake planets, `data/injections.json`)

10 realistic fake planets (limb-darkened, random crossing point up to 0.9 of the star's radius, 1-4 Earth radii,
1-30 days, sized for red dwarfs) planted into these stars' own light curves and run through the same search and
gates (seed 147).

- **Found above the cutoff: 9 of 10** (95% range 60-98%). **Also passed every cheap gate: 9 of 10** (60-98%).
  Every fake the search found also passed the cheap vetting tests.
- The one missed: 1.45 Earth radii at 5.4 d (584 ppm) on TIC 311188656, the eclipsing pair, whose own deep eclipses
  hide a small dip; the search found no peak at its period.

## Suggested test improvements

**None.** No fake planet was lost by a vetting test. One upside-down signal passed every other gate (14.06), below the
frozen bar, so it did not get through. The one missed fake sat on an eclipsing pair (search, not gates).

## Files

- `data/sample.csv`, `data/not_yet_searched.csv`: the stars searched and the ones left.
- `data/search.jsonl.gz`, `data/search_inv.jsonl.gz`: search output, real and upside-down.
- `data/triage.jsonl.gz`, `data/triage_inv.jsonl.gz`: cheap-gate results for every peak above SDE 8.
- `data/inject.jsonl`, `data/injections.json`: the fake planets and their summary.
- `numbers.json`: every number quoted above. `provenance.json`: code, inputs and versions.
- `scripts/`: `srch.py K N`, `inject_run.py K N NPER SEED`, `triage.py RUN_DIR`, `triage_rest.py RUN_DIR` (finishes a
  stopped real-data gate run, same code), `analyse.py RUN_DIR OUT [--record]`, `record_inject.py RUN_DIR OUT_JSON
  [--record]` (run from a work folder holding `sample.csv`; `record_inject.py` reads the cutoffs from
  `NUMBERS=<work>/out/numbers.json`).
