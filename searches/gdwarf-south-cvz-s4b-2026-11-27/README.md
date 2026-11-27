# Planets around Sun-like stars in the southern continuous-viewing zone, slice 4 part 2 (clean negative)

**In plain words:** we searched 40 more Sun-like stars that TESS watches almost non-stop near the south ecliptic
pole for small, regular dips a planet would make. Every strong signal was either already flagged by NASA's own
pipeline, a copy of a stronger signal, or failed the cheap light-curve checks. **No new planet candidate.**

Run 27 November 2026 by Claude (model `claude-opus-5-5`) for Derek, as an hourly search. Previous batch:
`searches/gdwarf-south-cvz-s4a-2026-11-27/` (PR #65, slice 4 part 1).

## What was searched

| | |
|---|---|
| Sample | 40 stars (`data/sample.csv`): rows 41-80 of PR #65's `slice4_remaining.csv` (= rows 311-350 of `../gdwarf-south-cvz-2026-11-26/data/not_yet_searched.csv`). Same 637-star sample: TIC dwarfs 5,300-6,000 K, T mag < 11, within 10° of the south ecliptic pole |
| Still to do | 158 stars (`data/slice4_remaining.csv`), back in the hourly queue |
| Overlap with other runs | 9 of the 40 had rows in the verdicts table, all from the single-dip search (a different test); none had a repeating-dip search |
| Data | TESS-SPOC full-frame light curves through the shared cache (`lccache`); no search errors, nothing unmeasured |
| Method | shared toolkit `tools/transit` at main `815832f`, periods 0.5-100 days; gates `calibration/periodic_gates_v5.yaml` (unchanged); signals that reuse a stronger signal's dips (`dup_of`) are counted as copies |
| Known-object lists | TOI list fetched 2026-11-27T03:08:43Z and CTOI list fetched 2026-11-27T03:27:41Z: no TOI or CTOI on these 40 stars (`data/toi_in_sample.csv`, `data/ctoi_in_sample.csv` are empty). SPOC TCE table from the shared cache; period ratios n/m up to 10 |

## What happened (numbers from `data/numbers.json`, `data/injections.json`)

1. **Noise baseline (upside-down null, same 40 stars):** 279 upside-down peaks vetted. The best one that passed every
   other gate scored SDE 11.43 (all-data score, TIC 177351052 at 46.5 d), below the frozen cutoff of 14.86; none passed
   on the per-season score. So **the frozen cutoffs (12.0 / 14.86) stand** for this batch.
2. **Above the cutoff:** 66 signals on 12 stars. 26 match a SPOC TCE (NASA's pipeline already flagged them; 5 stars),
   19 are copies of a stronger signal, **21 are new, and 0 of those passed the cheap gates** (first failure: wavy light
   between dips 12, only one dip really seen 6, a second eclipse between the dips 3):
   - Periods near 100 days (TIC 141423033, 55500860, 300446538, 177385193, and 271594769 next to its NASA-flagged
     ~100-d signal): these line up with the ~100-day instrument pattern earlier runs saw in this part of the sky, and
     each fails the flatness or one-dip check.
   - TIC 350822079, 300448815: NASA already lists strong 0.53-d and 0.56-d signals (these stars vary fast); the extra
     short periods found here fail the flatness check.
   - TIC 141975903: besides NASA's 0.515-d signal, a deep (1.8%) dip every 2.835 d with a second, shallower dip
     between them. That pattern is an eclipsing pair of stars (on this star or a neighbour), not a planet. Not checked
     further in this run; noted in the hourly ledger as a possible binary to look up.
   - TIC 349268522 at 0.96 d (443 ppm) also shows a second dip between the main ones (fails the secondary check).

## Fake planets (how much this search can see)

8 fake planets (1-4 Earth radii, periods 0.5-30 days, random stars of this batch, seed 31) were planted in these same
light curves and searched and vetted exactly like the real data (`data/injections.json`, raw rows in
`data/run/inject_*.jsonl`). **5 were found and 2 of those passed the cheap gates** (the others failed the flatness
check 2, the spin check 1).

| Fake planets | Planted | Found | Passed gates |
|---|---|---|---|
| 1-2 Earth radii, under 5 days | 2 | 1 | 0 |
| 1-2 Earth radii, 5-30 days | 3 | 1 | 0 |
| 2-4 Earth radii, under 5 days | 3 | 3 | 2 |
| 2-4 Earth radii, 5-30 days | 0 | 0 | 0 |

Only 8 fakes (time box), so each number is rough. Small planets are where this search is weakest.

## What a negative here means (and doesn't)

No strong, clean, new repeating dip below 100 days in these 40 stars' TESS data at the frozen cutoffs. Earth-size
planets, long periods and strongly spotted stars can still hide. Per-star results are in the shared verdicts table,
sample `gdwarfs-south-cvz-s4b` (run ids in `provenance.json`).

## Files

- `data/sample.csv` (40 searched), `data/slice4_remaining.csv` (158 queued)
- `data/run/search_*.jsonl`, `search_inv_*.jsonl` (search peaks, real and upside-down), `triage*.jsonl` (gates),
  `inject_*.jsonl` (fakes)
- `data/numbers.json`, `data/injections.json`
- `scripts/` (copied from the slice 4a batch, sample name changed): `prefetch.py` -> `srch.py K 4` -> `triage.py run`
  -> `analyse.py run . --record`; `inject_run.py K 4 2 31` -> `record_inject.py run injections.json --record`.
  All run from `data/` with `TT_MODEL` set. `srch_list.py` re-runs single stars if a worker stalls (not needed here).
- Light curves are not stored here; re-fetch with `scripts/prefetch.py` (shared cache).
