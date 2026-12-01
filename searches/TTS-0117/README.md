# TTS-0117: K-dwarf single-dip slices 5-7 re-checked under the version 4 rules

**Result: still no single transit on the 1,200 K dwarfs of slices 5-7; a clean negative under the newer rules too.**
No real lone dip passed every vetting test and stood above the version 4 cutoff. Re-measuring the dips the old
quiet-star test had thrown out let 3 more real dips (on 2 stars) and 3 more upside-down bumps through the tests, all
far below the cutoff (strongest real 8.43 against 15.82). No new search was run.

## The idea in plain words
Slices 5-7 of the K-dwarf single-dip hunt ([TTS-0093](../TTS-0093/), [TTS-0094](../TTS-0094/),
[TTS-0095](../TTS-0095/), 400 stars each) were judged on the version 2 single-dip rules. Version 4
(`calibration/single_transit_gates_v4.yaml`, in the pinned DIPLO 0.2.0) changed two things:
- the **quiet-star test** (C10) now allows a star's light to wobble up to 5 times its usual scatter around the dip
  (version 2: 2.5 times), because the old limit threw out real dips on stars with ordinary flicker;
- the **cutoff** (how strong a dip must be, "SES") is sized by how many stars a search covers, and never sits below
  the strongest upside-down bump of the same search. For 400 stars that is 24.50 for dips under 6 hours (version 2:
  30.93) and 15.82 for dips of 6 hours or more (version 2: 11.03, or the slice's own higher null).

A real dip thrown out only by the old quiet-star rule, or sitting between the old and new short-dip cutoffs, could
have been missed. This run checks.

## Method (scripts/s01_regate.py, s02_analyse.py, s03_verdicts.py)
- Inputs: each slice's saved `data/events.csv` (every dip and upside-down bump with score above 7 and its first
  failed gate) and `data/search.jsonl.gz`. The gates run in a fixed order and version 2 recorded the first failure,
  and only C10 and the cutoff changed, so:
  - events that first failed a gate before C10 fail version 4 the same way;
  - events that passed C10 under version 2 pass it under version 4, so their result stands;
  - **only the 209 events whose first failure was C10 (117 real, 92 upside-down, on 84 stars) were re-measured**
    (light curves through the cache, DIPLO 0.2.0 `single.metrics`) and run through every version 4 gate, including
    the asteroid look-up, real and upside-down identically. 0 unmeasured, no outages.
- Cutoff per slice: `sgates.ses_cutoffs(v4, 400, own upside-down survivors)`.
- Fake planets were **not** re-measured. The version 2 fakes in each slice's `inject.jsonl` were re-scored against
  the version 4 cutoffs; fakes whose only failure was C10 are counted as "could now pass" (an upper bound).

## Results (numbers.json, data/events_v4_TTS-009N.csv)
Re-measurement check: every re-measured event still has a quiet-star ratio of 2.5 or more (0 of 209 moved below the
old limit), so the re-measurement matches the original.

| Slice | Re-measured | Now pass C10, still fail later | Still fail C10 (ratio 5+) | Newly pass every gate (real / upside-down) | Cutoffs v4 (short / long) | Upside-down max (short / long) | Best real dip passing every gate | Real above cutoff |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 5 (TTS-0093) | 87 | 58 (C9 57, A1 1) | 24 | 3 / 2 | 24.50 / 15.82 | 12.18 / 8.69 | 10.44 (TIC 149625254, 11 h) | 0 |
| 6 (TTS-0094) | 57 | 34 (C9) | 22 | 0 / 1 | 24.50 / 15.82 | 18.40 / 11.42 | 8.88 (TIC 229795064, 11 h) | 0 |
| 7 (TTS-0095) | 65 | 61 (C9 60, P2 1) | 3 | 0 / 1 | 24.50 / 15.82 | 12.28 / 13.42 | 12.85 (TIC 229593785, 15 h) | 0 |

- Most dips the new quiet-star limit lets through then fail C9 (the dip's depth, re-measured locally, is not
  clearly above the noise): on a flickering star the dip does not stand out.
- The 3 newly passing real dips, all on slice 5 and all far below 15.82: TIC 7899784 (two 6-hour dips one day apart
  in sector 26, SES 7.42 and 7.22, ~0.6% deep) and TIC 230086327 (8 h, SES 8.43, 0.19%, sector 75). The 3 newly
  passing upside-down bumps score 7.6-8.9, the same strength, as expected for noise.
- Every slice's own upside-down maximum sits below the version 4 floor, so the floors set the cutoffs.

### What the search can find under version 4 (re-scored v2 fakes, 100 per size per slice)
| Planet size | Slice 5 v2 -> v4 | Slice 6 v2 -> v4 | Slice 7 v2 -> v4 | All three, v2 -> v4 |
| --- | --- | --- | --- | --- |
| 2 Earth radii | 0 -> 0 | 0 -> 0 | 0 -> 0 | 0/300 -> 0/300 (under 1%) |
| 3 Earth radii | 4 -> 0 | 0 -> 0 | 0 -> 0 | 4/300 -> 0/300 (under 1%) |
| 4 Earth radii | 15 -> 7 | 11 -> 3 | 7 -> 3 | 33/300 (7.9-15.0%) -> 13/300 (2.5-7.3%) |
| 6 Earth radii | 24 -> 31 (up to 33) | 16 -> 25 | 24 -> 30 (up to 31) | 64/300 (17.1-26.3%) -> 86-89/300 (23.8-35.1%) |

95% ranges are Wilson intervals. Version 4 trades small long dips for bigger short ones: the lower short-dip cutoff
(24.50) keeps more 6-Earth-radius fakes, while the higher long-dip cutoff (15.82) loses 3- and 4-Earth-radius fakes
whose dips last 6 hours or more. In total the three slices keep about the same number of fakes (101 of 1,200 under
version 2, 99-102 under version 4). This trade-off was measured when version 4 was frozen (its file reports 234 ->
229 fakes on four other slices).

## Suggested test improvements
- **The long-dip floor (15.82) costs small planets on these slices (likely).** Fakes of 3-4 Earth radii recovered
  fell from 37/600 (4.5-8.4%) under version 2 to 13/600 (1.3-3.7%) under version 4, the ranges do not overlap,
  and the cause is the long-dip cutoff rising from 11.03-13.42 to 15.82 (source: each slice's `inject.jsonl`
  re-scored in `numbers.json`). Cost of lowering it to each slice's own upside-down maximum (8.69 / 11.42 / 13.42):
  on these slices no upside-down bump would get through (by construction), but the floor exists because one other
  400-star slice (TTS-0081) had an upside-down long bump at 15.82, so lowering it would let roughly one noise bump
  through in some future slices. A decision for the coordinator; this run changes no test.

## Records
- Verdicts: new `search.ses` rows per star under version 4 for samples `single-transit-k-dwarfs-s5/-s6/-s7`
  (run ids in `data/verdict_runs.json` and `provenance.json`); the slices' version 2 `search.ses` rows are marked
  superseded with `vd.supersede()` (by `TTS-0117`). Their `search.screened` rows still stand.
- Re-measured events with every gate result: `data/regated.jsonl.gz`; full version 4 event tables:
  `data/events_v4_TTS-0093.csv`, `_TTS-0094.csv`, `_TTS-0095.csv`.
- Recompute: `NUMBA_NUM_THREADS=1 python3 scripts/s01_regate.py && python3 scripts/s02_analyse.py` with DIPLO 0.2.0
  installed (requirements.lock); about 6 minutes on 4 cores.
- Literature look-up: not run, since no dip survived (no case).
- AI assistance: run and written up by an AI helper (model id in `provenance.json`).
