# TTS-0313: small planets around red dwarfs near the north ecliptic pole, re-searched, slice 9 (no candidate)

**In plain words:** we searched the next 16 red dwarfs from planet run 1 ([TTS-0003](../TTS-0003/)) again, with the newest
official DIPLO (0.20.1) and its newest cheap vetting tests (`periodic_gates_v12`). **No candidate.** Two new signals rose
above the noise bar; both failed a cheap vetting test (one is probably a pair of stars eclipsing each other, the other is a
few stray dips lined up). Ten other signals above the bar (on 6 stars) are on NASA's lists already. The search found all 10
planted fake planets and the tests kept 9 of them.

Run 10 December 2026 (10:41-11:40 UTC, 2:41-3:40 AM Pacific) by Claude (model `claude-sonnet-5-5`), hourly discovery
search, queue file Q-0029. Verdict rows: sample `mdwarfs-nep-rerun-s9` in the shared verdicts table (runs
`2026-12-10_mdwarfs-nep-rerun-s9_e3806e` real, `_e6a7ae` upside-down, `_662487` fake planets).

**Prediction (written before the run):** no candidate survives; fewer than 1 in 4 fakes back would make the result
*unmeasured*. **Result: met.** No candidate; 10 of 10 fakes found, so the negative counts.

## What was searched

| | |
|---|---|
| Sample | 16 stars (`data/sample.csv`): the next 16 brightest of the red dwarfs near the north ecliptic pole with 20+ TESS sectors that planet run 1 searched; the first 16 rows of [TTS-0147](../TTS-0147/)'s `data/not_yet_searched.csv`. 178 are left (`data/not_yet_searched.csv`) |
| Data | TESS-SPOC light curves through the shared cache (`lccache`); 16 of 16 searched, 0 unmeasured, 0 search or gate errors |
| Method | Same scripts as TTS-0147 (`scripts/`), changed only in sample, folder, fake-planet seed (313) and gates: `calibration/periodic_gates_v12.yaml`, the newest set shipped with the DIPLO that ran. Signals per star and the null cutoff from `pipeline.candidate_rows` / `pipeline.null_cutoffs`, the same code for real and upside-down rows |
| DIPLO | 0.20.1, the newest official release (`tools/hunt_diplo.py`: source `pypi-latest`; PyPI releases carry no commit id, so none is recorded). The pin in `requirements.lock` is also 0.20.1 |
| Known-object lists | Fetched 2026-12-10 01:46 UTC (TOI, CTOI, NASA confirmed planets); T16 2026-11-26; SPOC TCE table file date 2026-11-26 (`provenance.json`); period ratios n/m up to 10. NASA's full-frame (TESS-SPOC FFI) reports were not checked: nothing here says NASA missed a signal |
| Pre-filter | `data/prefilter.csv`. Two of the 16 are on published lists: TIC 356016119 (TOI-2094, confirmed planet at 18.79 d) and TIC 420112589 (TOI-1452, confirmed planet at 11.06 d). They stayed in the sample on purpose, as checks on known objects; both were found at their listed periods. The Gaia DR4 eclipsing-binary list was unmeasured (Heidelberg failed twice, ESA answered HTTP 500), so a Gaia eclipsing listing cannot be ruled out for any star |

## What happened (numbers from `numbers.json`)

1. **Noise baseline (upside-down copies of the same 16 stars):** 164 upside-down peaks vetted. Two upside-down signals
   passed every other gate: TIC 307957392 at 1.54 d (score 14.11, all-data mode) and TIC 233730720 at 8.35 d (10.39).
   Neither is above the frozen cutoffs (12.0 per season, 14.86 all data), so the cutoffs stand.
2. **Above the cutoff:** 35 real search rows (of 146 vetted) = 12 separate signals on 7 stars.
   - Already known (10 signals, 6 stars): TIC 420112589 = TOI-1452 (11.06 d); TIC 356016119 = TOI-2094 (18.79 d);
     TIC 219428571 (14.49 d), TIC 229760249 (0.670 d), TIC 219787770 (0.608, 0.840, 5.78 d) and TIC 258922572 (0.732,
     0.549 d) match SPOC detection-table entries.
   - New signals, both failed a cheap test: TIC 258922572 at 2.013 d (odd and even dips differ, G1_oe; the star
     already has a very strong 0.732 d eclipse-like signal, so this is most likely the same pair); TIC 289589304 at
     122.1 d, about 1,500 ppm (only a few single dips, G1_single; stray dips lined up by the search, not repeats).
   - **Passed every cheap test: 0.**
3. **Below the cutoff:** no real signal over 20 days passed every other gate (`real_long_best_below_cut` is empty), and no
   upside-down signal over 20 days did either.

No deep tests, TRICERATOPS or literature look-up were run: nothing survived. TRICERATOPS needs no queue entry.

## How sensitive the search is (fake planets, `data/injections.json`)

10 realistic fake planets (limb-darkened, impact parameter up to 0.9, 1-4 Earth radii, 1-30 days, sized for red dwarfs)
planted in these stars' own light curves (seed 313) and run through the same search and gates.

- **Found above the cutoff: 10 of 10** (95% range 72-100%). **Also passed every cheap gate: 9 of 10** (60-98%).
- The one the vetting tests dropped: 2.5 Earth radii at 7.1 d on TIC 353895848, ruled out by the secondary-eclipse test
  (G1_sec; found with score 554). One case is a hunch at most (see below). Brightness bins: all 16 stars are T 12.22-12.30,
  so one bin; 10 of 10 found, well above the 1-in-4 bar for "too faint to tell".

## Hunch

Hunch: none this run. (Slices 1-9 of this list have now found no candidate; 8 earlier slices were run on older DIPLO
versions, so this one says nothing about a trend.)

## Suggested test improvements

**None.** One fake of 10 was lost by a vetting test (G1_sec); that is within the range of chance for 10 trials
(1/10, 95% range 2-40%), no upside-down signal got through, and nothing here would justify changing a gate.

## Files

- `data/sample.csv`, `data/not_yet_searched.csv`: the stars searched and the ones left. `data/prefilter*.csv`,
  `data/to_hunt.csv`, `data/already_listed.csv`, `data/prefilter_sources.json`: the pre-filter run.
- `data/search.jsonl.gz`, `data/search_inv.jsonl.gz`: search output, real and upside-down.
- `data/triage.jsonl.gz`, `data/triage_inv.jsonl.gz`: cheap-gate results for every peak above SDE 8.
- `data/inject.jsonl`, `data/injections.json`: the fake planets and their summary.
- `numbers.json`: every number quoted above. `provenance.json`: code, inputs and versions.
- `scripts/`: `srch.py K N`, `inject_run.py K N NPER SEED`, `triage.py RUN_DIR`, `analyse.py RUN_DIR OUT_DIR [--record]`,
  `record_inject.py RUN_DIR OUT_JSON [--record]` (run from a work folder holding `sample.csv`).
