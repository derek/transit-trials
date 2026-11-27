# Planets around Sun-like stars in the southern continuous-viewing zone, slice 4 part 4 (clean negative)

**In plain words:** we searched 40 more Sun-like stars that TESS watches almost non-stop near the south ecliptic
pole for small, regular dips a planet would make. Only three new signals stood out from the noise, and each failed a
cheap light-curve check. **No new planet candidate.**

Run 27 November 2026 by Claude (model `claude-opus-5-5`) for Derek, as an hourly search. Previous batch:
`searches/gdwarf-south-cvz-s4c-2026-11-27/` (PR #72, slice 4 part 3).

## What was searched

| | |
|---|---|
| Sample | 40 stars (`data/sample.csv`): rows 391-430 of `../gdwarf-south-cvz-2026-11-26/data/not_yet_searched.csv` (= rows 41-80 of PR #68's `slice4_remaining.csv`). Same 637-star sample: TIC dwarfs 5,300-6,000 K, T mag < 11, within 10° of the south ecliptic pole |
| Still to do | 78 stars (`data/slice4_remaining.csv`, rows 431-508), back in the hourly queue |
| Overlap with other runs | 4 of the 40 had rows in the verdicts table, all from the single-dip search (a different test); none had a repeating-dip search |
| Data | TESS-SPOC full-frame light curves through the shared cache (`lccache`); no search errors, nothing unmeasured |
| Method | shared toolkit `tools/transit` at main `8807212`, periods 0.5-100 days; gates `calibration/periodic_gates_v5.yaml` (unchanged); signals that reuse a stronger signal's dips (`dup_of`) are counted as copies |
| Known-object lists | TOI list fetched 2026-11-27T03:08:43Z and CTOI list fetched 2026-11-27T03:27:41Z: no TOI or CTOI on these 40 stars (`data/toi_in_sample.csv`, `data/ctoi_in_sample.csv` are empty). SPOC TCE table from the shared cache; period ratios n/m up to 10 |

## What happened (numbers from `data/numbers.json`, `data/injections.json`)

1. **Noise baseline (upside-down null, same 40 stars):** 243 upside-down peaks vetted. The best one that passed every
   other gate scored SDE 14.08 (all-data score, TIC 453081507 at 4.51 d), just below the frozen cutoff of 14.86; none
   passed on the per-season score. So **the frozen cutoffs (12.0 / 14.86) stand** for this batch.
2. **Above the cutoff:** 4 signals on 3 stars. None match a SPOC TCE, 1 is a copy of a stronger signal, **3 are new,
   and 0 of those passed the cheap gates**:
   - TIC 382160143, 0.579 d, 190 ppm (SDE 26): the light between dips is wavy (flatness check) and the dip is too
     long for a planet around this star (duration check). Most likely the star's own variability.
   - TIC 349478085, 91.0 d, 0.2% deep: near the ~100-day instrument pattern earlier runs saw in this part of the sky;
     fails the flatness check and only one dip is really seen.
   - TIC 140658484, 7.242 d, 51 ppm (SDE 15.0, just above 14.86): passes every check except the seasons check (the
     dips are not seen consistently from one year to the next). A very shallow signal like this is the kind the
     upside-down run also produces at SDE ~14, so it is noise-level; noted only as a weak lead to re-check when
     more TESS sectors arrive.

## Fake planets (how much this search can see)

8 fake planets (1-4 Earth radii, periods 0.5-30 days, random stars of this batch, seed 41) were planted in these same
light curves and searched and vetted exactly like the real data (`data/injections.json`, raw rows in
`data/run/inject_*.jsonl`). **7 were found and 4 of those passed the cheap gates** (the others failed the flatness
check 2, the odd/even check 1).

| Fake planets | Planted | Found | Passed gates |
|---|---|---|---|
| 1-2 Earth radii, under 5 days | 1 | 1 | 0 |
| 1-2 Earth radii, 5-30 days | 0 | 0 | 0 |
| 2-4 Earth radii, under 5 days | 4 | 3 | 2 |
| 2-4 Earth radii, 5-30 days | 3 | 3 | 2 |

Only 8 fakes (time box), so each number is rough. Small planets are where this search is weakest.

## What a negative here means (and doesn't)

No strong, clean, new repeating dip below 100 days in these 40 stars' TESS data at the frozen cutoffs. Earth-size
planets, long periods and strongly spotted stars can still hide. Per-star results are in the shared verdicts table,
sample `gdwarfs-south-cvz-s4d` (run ids in `provenance.json`).

## Files

- `data/sample.csv` (40 searched), `data/slice4_remaining.csv` (78 queued)
- `data/run/search_*.jsonl`, `search_inv_*.jsonl` (search peaks, real and upside-down), `triage*.jsonl` (gates),
  `inject_*.jsonl` (fakes)
- `data/numbers.json`, `data/injections.json`
- `scripts/` (copied from the slice 4b batch, sample name changed): `prefetch.py` -> `srch.py K 4` -> `triage.py run`
  -> `analyse.py run . --record`; `inject_run.py K 4 2 41` -> `record_inject.py run injections.json --record`.
  All run from `data/` with `TT_MODEL` set. `srch_list.py` re-runs single stars if a worker stalls (not needed here).
- Light curves are not stored here; re-fetch with `scripts/prefetch.py` (shared cache).
