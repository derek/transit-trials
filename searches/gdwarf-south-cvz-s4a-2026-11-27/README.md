# Planets around Sun-like stars in the southern continuous-viewing zone, slice 4 part 1 (clean negative)

**In plain words:** we searched 40 more Sun-like stars that TESS watches almost non-stop near the south ecliptic
pole for small, regular dips a planet would make. Every strong signal was either already flagged by NASA's own
pipeline, a copy of a stronger signal, or failed the cheap light-curve checks. **No new planet candidate.** One
community candidate on these stars (CTOI 349304574.01) does **not** show up in the TESS data at its listed depth.

Run 27 November 2026 by Claude (model `claude-opus-5-5`) for Derek, as an hourly search. Previous batch:
`searches/gdwarf-south-cvz-s3c-2026-11-27/` (PR #62: last 30 of slice 3 + first 10 of slice 4).

## What was searched

| | |
|---|---|
| Sample | 40 stars (`data/sample.csv`): rows 1-40 of PR #62's `slice4_remaining.csv` (= rows 271-310 of `../gdwarf-south-cvz-2026-11-26/data/not_yet_searched.csv`). Same 637-star sample: TIC dwarfs 5,300-6,000 K, T mag < 11, within 10° of the south ecliptic pole |
| Still to do | 198 stars (`data/slice4_remaining.csv`), back in the hourly queue |
| Overlap with other runs | 6 of the 40 had rows in the verdicts table, all from the single-dip search (a different test); none had a repeating-dip search |
| Data | TESS-SPOC full-frame light curves through the shared cache (`lccache`); nothing unmeasured. One star (TIC 382260314) stalled for 14 minutes inside the search and was killed, then searched again on its own in 2.5 minutes (`scripts/srch_list.py`); the cause looked transient (the light curve itself is normal) |
| Method | shared toolkit `tools/transit` at main `29a8837`, periods 0.5-100 days; gates `calibration/periodic_gates_v5.yaml` (unchanged); signals that reuse a stronger signal's dips (`dup_of`) are counted as copies |
| Known-object lists | TOI list fetched 2026-11-27T03:08:43Z (no TOI on these stars), CTOI list fetched 2026-11-27T03:27:41Z (one CTOI, `data/ctoi_in_sample.csv`), SPOC TCE table from the shared cache; period ratios n/m up to 10 |

## What happened (numbers from `data/numbers.json`, `data/injections.json`)

1. **Noise baseline (upside-down null, same 40 stars):** 277 upside-down peaks vetted. The best one that passed every
   other gate scored SDE 12.51 (all-data score, TIC 38908399 at 36.5 d), below the frozen cutoff of 14.86; none passed
   on the per-season score. So **the frozen cutoffs (12.0 / 14.86) stand** for this batch.
2. **Above the cutoff:** 23 signals on 6 stars. 10 match a SPOC TCE (NASA's pipeline already flagged them; 3 stars),
   4 are copies of a stronger signal, **9 are new, and 0 of those passed the cheap gates** (first failure: wavy light
   between dips 7, one-season-only 1, odd/even dips differ 1):
   - TIC 300327482: NASA already lists 0.528-d and 0.594-d signals (extremely strong); three more at
     0.73, 0.86 and 1.25 d fail the flatness check. Two unrelated short periods on one star usually means light from
     more than one star (a blend) or a very active star, not planets.
   - TIC 141611985 (66.6 d, ~99 d x3) and TIC 350478801 (99.4 d, next to NASA-flagged 99.6-99.9 d signals): periods
     near 100 days on these stars line up with the ~100-day pattern earlier runs saw in this part of the sky; they fail
     the flatness or odd/even checks.
   - TIC 167554282 at 35.9 d (239 ppm): seen in only one observing season (fails the seasons check).
3. **Known community candidate:** CTOI 349304574.01 (TIC 349304574, listed at 6.548 d, 1,863 ppm deep, 3.6 Earth
   radii, from a 2023 community submission) was **not found**: no search peak within 1% of 6.548 d (or half or
   double). A direct box fit at 6.50-6.60 d over all 34 TESS-SPOC sectors finds at most ~180 ppm, about a tenth of the
   listed depth, which 288 predicted transits would show clearly. So the TESS-SPOC data do not support this CTOI as
   listed (its listed epoch, BJD 2516311.8, is also about 150 years in the future, so the entry itself looks garbled). This is a note for our own records, not a
   disposition; nothing was sent outside the project. Verdict row: run `2026-11-27_gdwarfs-south-cvz-s4a_f76522`.

## Fake planets (how much this search can see)

8 fake planets (1-4 Earth radii, periods 0.5-30 days, random stars of this batch) were planted in these same light
curves and searched and vetted exactly like the real data (`data/injections.json`, raw rows in `data/run/inject_*.jsonl`).
**4 were found and 3 of those passed the cheap gates** (the other failed the flatness check).

| Fake planets | Planted | Found | Passed gates |
|---|---|---|---|
| 1-2 Earth radii, under 5 days | 2 | 2 | 1 |
| 1-2 Earth radii, 5-30 days | 3 | 0 | 0 |
| 2-4 Earth radii, under 5 days | 0 | 0 | 0 |
| 2-4 Earth radii, 5-30 days | 3 | 2 | 2 |

Only 8 fakes (time box), so each number is rough. Small planets on longer periods are where this search is weakest.

## What a negative here means (and doesn't)

No strong, clean, new repeating dip below 100 days in these 40 stars' TESS data at the frozen cutoffs. Earth-size
planets beyond ~5 days, long periods and strongly spotted stars can still hide. Per-star results are in the shared
verdicts table, sample `gdwarfs-south-cvz-s4a` (run ids in `provenance.json`).

## Files

- `data/sample.csv` (40 searched), `data/slice4_remaining.csv` (198 queued), `data/ctoi_in_sample.csv`
- `data/run/search_*.jsonl`, `search_inv_*.jsonl` (search peaks, real and upside-down; files 4-9 are the stars of
  process 3 finished one by one), `triage*.jsonl` (gates), `inject_*.jsonl` (fakes)
- `data/numbers.json`, `data/injections.json`
- `scripts/` (copied from the slice 3c batch, sample name changed, plus `srch_list.py`): `prefetch.py` -> `srch.py K 4`
  -> `triage.py run` -> `analyse.py run . --record`; `inject_run.py K 4 2 30` -> `record_inject.py run injections.json --record`.
  All run from `data/` with `TT_MODEL` set.
- Light curves are not stored here; re-fetch with `scripts/prefetch.py` (shared cache).
