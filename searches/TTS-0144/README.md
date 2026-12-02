# TTS-0144: small planets around red dwarfs near the north ecliptic pole, re-searched with today's toolkit, slice 7 (no candidate)

**In plain words:** we searched the next 16 red dwarfs from planet run 1 ([TTS-0003](../TTS-0003/), 25 Nov 2026)
again, with the shared toolkit (DIPLO 0.3.0) and today's frozen vetting tests. **No candidate.** Only one star had a
signal above the noise bar: TIC 258799793 repeats every 0.5097 days, and that rhythm is already on NASA's automatic
signal list (SPOC TCE). It also shows a second dip halfway between the main ones and lines up exactly with the
star's own spin rhythm, the marks of a spotted, fast-spinning star or a close pair of stars, not of a planet. No
new signal cleared the bar. The search found 7 of 10 planted fake planets, and the tests kept all 7; the three it
missed were the smallest, shallowest ones (1.0-1.4 Earth radii, 16-21 days).

Run 2 December 2026 by Claude (model `claude-opus-5-5`) for Derek (hourly discovery search). Verdict rows: sample
`mdwarfs-nep-rerun-s7` in the shared verdicts table (runs `2026-12-02_mdwarfs-nep-rerun-s7_231b9c` real,
`_bce6ad` upside-down, `_660064` fake planets).

## What was searched

| | |
|---|---|
| Sample | 16 stars (`data/sample.csv`): the next 16 brightest (T mag 12.05-12.15, 3,278-3,816 K) of the red dwarfs near the north ecliptic pole with 20+ TESS sectors that planet run 1 searched; the first 16 rows of [TTS-0141](../TTS-0141/)'s `data/not_yet_searched.csv`. Verdicts table checked before the run: none had been searched by any sample other than planet run 1 |
| Not searched yet | 225 stars, `data/not_yet_searched.csv` (brightest first) |
| Data | TESS-SPOC light curves through the shared cache (`lccache`); 16 of 16 searched, 0 unmeasured, 0 search or gate errors |
| Method | Same scripts as [TTS-0141](../TTS-0141/), changed only in sample name, folder and the fake planets' seed (144): DIPLO 0.3.0 (the current pin in `requirements.lock`) with the frozen cheap gates `calibration/periodic_gates_v8.yaml`. Signals per star and the null cutoff from `pipeline.candidate_rows` / `pipeline.null_cutoffs`, the same code for real and upside-down rows |
| Known-object lists | TOI list fetched 2026-12-02T07:32:40Z, CTOI 2026-12-02T07:31:10Z, NASA confirmed planets 2026-12-01T22:49:30Z, T16 2026-11-26T20:49:44Z, SPOC TCE table (file date 2026-11-26T02:54:23Z) (`data/known_lists_fetched.json`); period ratios n/m up to 10 |
| Run time | install ~2 min; search 25 min (07:50-08:15 UTC, 4 processes, fakes alongside); gates 10 min (08:16-08:26 UTC); whole run ~50 min |

## What happened (numbers from `numbers.json`)

1. **Noise baseline (upside-down null, the same 16 stars, the same code):** 151 upside-down peaks vetted. The best
   upside-down signal passing every other gate scored 11.34 (TIC 233501728, 3.85 d), below the frozen cutoffs (12.0
   per season, 14.86 all data), which stand.
2. **Above the cutoff:** 9 real search rows (of 135 vetted), which are 1 separate signal on 1 star (the rest are
   copies of its dips, `dup_of`): TIC 258799793 (3,595 K, 0.56 Sun radii) at 0.5097 d, 5,279 ppm deep, score 24.2.
   It matches NASA's SPOC TCE list (not a TOI or CTOI). It also fails the cheap checks on its own: a second dip
   halfway between (G1_sec 91.6 vs < 3), light around the dip not flat (G1_oot), exactly 4 times the star's measured
   spin rhythm (G1_echo), and a typical dip much shallower than the average (G1b_consistency 0.34 vs > 0.5). A
   spotted, fast-spinning star or a close pair of stars. Not ours to claim either way.
3. **New signals above the cutoff:** none.

No deep tests, TRICERATOPS or literature look-up were run (nothing here is claimed as new).

**Below the cutoff:** the best real signal over 20 days that passed every quality gate scored 11.57 in the all-data
mode (TIC 329250769, 37.48 d, 614 ppm), well under that mode's cutoff of 14.86 and about the size of the best
upside-down (noise) signal (11.34). Noise-level; not a lead. No upside-down signal over 20 days passed every other gate.

## How sensitive the search is (fake planets, `data/injections.json`)

10 realistic fake planets (limb-darkened, random crossing point up to 0.9 of the star's radius, 1-4 Earth radii,
1-30 days, sized for red dwarfs) planted into these stars' own light curves and run through the same search and
gates (seed 144).

- **Found above the cutoff: 7 of 10** (95% range 40-89%). **Also passed every cheap gate: 7 of 10** (40-89%).
  Every fake the search found also passed the cheap vetting tests.
- Found and kept: all 4 at 2-4 Earth radii, and 3 smaller ones (1.21 Earth radii at 3.73 d, 900 ppm; 1.30 at
  4.51 d; 1.43 at 19.6 d).
- The three missed: 1.01 Earth radii at 21.1 d (276 ppm, TIC 258799793, the spotted star above), 1.26 at 16.1 d
  (440 ppm) and 1.36 at 17.6 d (520 ppm). No peak within 1% of their periods (or half, double) came out of the
  search at all. These are the shallowest, longest-period fakes, where a search is expected to run out of
  sensitivity; with 3 trials it is not a measured weakness.

## Suggested test improvements

**None.** No fake planet was lost by a vetting test, and no upside-down signal got through. The three missed fakes
were never found by the search itself (small, shallow, long period), too few to measure a weakness.

## Files

- `data/sample.csv`, `data/not_yet_searched.csv`: the stars searched and the ones left.
- `data/search.jsonl.gz`, `data/search_inv.jsonl.gz`: search output, real and upside-down.
- `data/triage.jsonl.gz`, `data/triage_inv.jsonl.gz`: cheap-gate results for every peak above SDE 8.
- `data/inject.jsonl`, `data/injections.json`: the fake planets and their summary.
- `numbers.json`: every number quoted above. `provenance.json`: code, inputs and versions.
- `scripts/`: `srch.py K N`, `inject_run.py K N NPER SEED`, `triage.py RUN_DIR`, `analyse.py RUN_DIR OUT [--record]`,
  `record_inject.py RUN_DIR OUT_JSON [--record]` (run from a work folder holding `sample.csv`; `record_inject.py`
  reads the cutoffs from `NUMBERS=<work>/out/numbers.json`).
