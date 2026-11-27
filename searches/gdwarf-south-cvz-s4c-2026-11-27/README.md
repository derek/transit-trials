# Planets around Sun-like stars in the southern continuous-viewing zone, slice 4 part 3 (clean negative)

**In plain words:** we searched 40 more Sun-like stars that TESS watches almost non-stop near the south ecliptic
pole for small, regular dips a planet would make. Every strong signal was either already flagged by NASA's own
pipeline, a copy of a stronger signal, or failed the cheap light-curve checks. **No new planet candidate.**

Run 27 November 2026 by Claude (model `claude-opus-5-5`) for Derek, as an hourly search. Previous batch:
`searches/gdwarf-south-cvz-s4b-2026-11-27/` (PR #68).

## What was searched

| | |
|---|---|
| Sample | 40 stars (`data/sample.csv`): rows 1-40 of PR #68's `slice4_remaining.csv` (= rows 351-390 of `../gdwarf-south-cvz-2026-11-26/data/not_yet_searched.csv`). Same 637-star sample: TIC dwarfs 5,300-6,000 K, T mag < 11, within 10° of the south ecliptic pole |
| Still to do | 118 stars (`data/slice4_remaining.csv`), back in the hourly queue |
| Overlap with other runs | 11 of the 40 had rows in the verdicts table, from the single-dip, circumbinary and eclipse-timing searches (different tests); none had a repeating-dip search. One is TIC 300560295, our own triple-star case |
| Data | TESS-SPOC full-frame light curves through the shared cache (`lccache`); nothing unmeasured, no stalls |
| Method | shared toolkit `tools/transit` at main `841ce27` (no `tools/` or `calibration/` change up to `8807212`), periods 0.5-100 days; gates `calibration/periodic_gates_v5.yaml` (unchanged); signals that reuse a stronger signal's dips (`dup_of`) are counted as copies |
| Known-object lists | TOI list fetched 2026-11-27T03:08:43Z (no TOI on these stars), CTOI list fetched 2026-11-27T03:27:41Z (one CTOI, `data/ctoi_in_sample.csv`), SPOC TCE table from the shared cache; period ratios n/m up to 10 |

## What happened (numbers from `data/numbers.json`, `data/injections.json`)

1. **Noise baseline (upside-down null, same 40 stars):** 249 upside-down peaks vetted. The best one that passed every
   other gate scored SDE 12.83 (all-data score, TIC 349573418 at 59.5 d), below the frozen cutoff of 14.86; none passed
   on the per-season score. So **the frozen cutoffs (12.0 / 14.86) stand** for this batch.
2. **Above the cutoff:** 34 signals on 11 stars. 16 match a SPOC TCE (NASA's pipeline already flagged them; 2 stars),
   4 are copies of a stronger signal, **14 are new, and 0 of those passed the cheap gates** (first failure: second
   eclipse 5, wavy light between dips 3, one dip only 2, too weak 2, one season only 1, odd/even dips differ 1):
   - TIC 300560295 is the eclipsing triple star already in `cases/TIC300560295/`. Its 10.294-day eclipses were found
     and matched NASA's list and the community entry CTOI 300560295.01 (2019, listed as a 10.289-day planet
     candidate of ~18 Earth radii; our case shows it is two stars eclipsing). Two extra short signals (0.94, 0.79 d) are
     leftovers of those deep eclipses and fail the checks.
   - TIC 278776948: NASA lists a strong 0.894-day signal; four more at 4.9-8.5 days all have the same ~2,300 ppm depth
     and fail the second-eclipse or flatness check, so they are echoes of the strong variation, not separate planets.
   - TIC 177309083 (63.0 d, 2,750 ppm) and TIC 300508712 (69.8 d) show a second dip between the main ones, the
     signature of a pair of stars (or an instrument pattern), not a planet.
   - Periods near 90-100 days on TIC 260476107, 55523322 and 141609430 line up with the ~100-day pattern earlier runs saw
     in this part of the sky; they fail the seasons, one-dip or odd/even checks.

## Fake planets (how much this search can see)

8 fake planets (1-4 Earth radii, periods 0.5-30 days, random stars of this batch) were planted in these same light
curves and searched and vetted exactly like the real data (`data/injections.json`, raw rows in `data/run/inject_*.jsonl`).
**6 were found and 5 of those passed the cheap gates** (the other failed the flatness check).

| Fake planets | Planted | Found | Passed gates |
|---|---|---|---|
| 1-2 Earth radii, under 5 days | 1 | 1 | 1 |
| 1-2 Earth radii, 5-30 days | 3 | 2 | 2 |
| 2-4 Earth radii, under 5 days | 2 | 1 | 0 |
| 2-4 Earth radii, 5-30 days | 2 | 2 | 2 |

Only 8 fakes (time box), so each number is rough.

## What a negative here means (and doesn't)

No strong, clean, new repeating dip below 100 days in these 40 stars' TESS data at the frozen cutoffs. Earth-size
planets, long periods and strongly spotted stars can still hide. Per-star results are in the shared verdicts table,
sample `gdwarfs-south-cvz-s4c` (run ids in `provenance.json`).

## Files

- `data/sample.csv` (40 searched), `data/slice4_remaining.csv` (118 queued)
- `data/run/search_*.jsonl`, `search_inv_*.jsonl` (search peaks, real and upside-down), `triage*.jsonl` (gates),
  `inject_*.jsonl` (fakes)
- `data/numbers.json`, `data/injections.json`, `data/toi_in_sample.csv` (empty), `data/ctoi_in_sample.csv`
- `scripts/` (copied from the slice 4b batch, sample name changed): `prefetch.py` -> `srch.py K 4` -> `triage.py run`
  -> `analyse.py run . --record`; `inject_run.py K 4 2 32` -> `record_inject.py run injections.json --record`.
  All run from `data/` with `TT_MODEL` set. `srch_list.py` re-runs single stars if a worker stalls (not needed here).
- Light curves are not stored here; re-fetch with `scripts/prefetch.py` (shared cache).
