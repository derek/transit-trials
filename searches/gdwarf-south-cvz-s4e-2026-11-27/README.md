# Planets around Sun-like stars in the southern continuous-viewing zone, slice 4 part 5 (clean negative)

**In plain words:** we searched 40 more Sun-like stars that TESS watches almost non-stop near the south ecliptic
pole for small, regular dips a planet would make. Most strong signals were already on NASA's own pipeline list;
the three new ones failed the cheap light-curve checks. **No new planet candidate.**

Run 27 November 2026 by Claude (model `claude-opus-5-5`) for Derek, as an hourly search. Previous batches:
`searches/gdwarf-south-cvz-s4c-2026-11-27/` (PR #72) and slice 4d (PR #74).

## What was searched

| | |
|---|---|
| Sample | 40 stars (`data/sample.csv`): rows 431-470 of `../gdwarf-south-cvz-2026-11-26/data/not_yet_searched.csv` (= rows 41-80 of PR #72's `slice4_remaining.csv`). Same 637-star sample: TIC dwarfs 5,300-6,000 K, T mag < 11, within 10° of the south ecliptic pole |
| Still to do | 38 stars (`data/slice4_remaining.csv`, rows 471-508), back in the hourly queue: the last G-dwarf batch |
| Overlap with other runs | 7 of the 40 had rows in the verdicts table, all from the single-dip search (a different test); none had a repeating-dip search |
| Data | TESS-SPOC full-frame light curves through the shared cache (`lccache`); nothing unmeasured, no stalls |
| Method | shared toolkit `tools/transit` at main `d145a0b`, periods 0.5-100 days; gates `calibration/periodic_gates_v6.yaml` (current frozen set, adds the starspot-echo check from PR #73; search cutoffs unchanged at 12.0 / 14.86); signals that reuse a stronger signal's dips (`dup_of`) count as copies |
| Known-object lists | TOI list fetched 2026-11-27T03:08:43Z and CTOI list fetched 2026-11-27T03:27:41Z (no TOI or CTOI on these stars; `data/toi_in_sample.csv`, `data/ctoi_in_sample.csv` empty), SPOC TCE table from the shared cache; period ratios n/m up to 10 |

## What happened (numbers from `data/numbers.json`, `data/injections.json`)

1. **Noise baseline (upside-down null, same 40 stars):** 264 upside-down peaks vetted. The best one that passed every
   other gate scored SDE 12.76 (all-data score, TIC 300651835 at 3.335 d), below the frozen cutoff of 14.86; none passed
   on the per-season score. So **the frozen cutoffs (12.0 / 14.86) stand** for this batch.
2. **Above the cutoff:** 14 signals on 7 stars. 11 match a SPOC TCE (NASA's pipeline already flagged them; 5 stars),
   none are copies, **3 are new, and 0 of those passed the cheap gates**:
   - TIC 358806415, 0.515 d, 58 ppm: too weak (signal-to-noise below the cutoff).
   - TIC 349269701, 46.0 d, 251 ppm: the score comes from one dip only. This star also has a NASA-listed 0.516-day signal.
   - TIC 300651835, 0.688 d, 46 ppm: a second dip half-way between the main ones, the signature of a pair of stars or of
     starspot variation, not a planet. The same star gave the strongest upside-down signal, so its light is just noisy.
   - The NASA-listed signals include a strong 0.686-day signal on TIC 55522986 (six peaks, all the same signal) and long
     periods near 56 and 98 days on TIC 279251590 and 364588501.

## Fake planets (how much this search can see)

8 fake planets (1-4 Earth radii, periods 0.5-30 days, random stars of this batch) were planted in these same light
curves and searched and vetted exactly like the real data (`data/injections.json`, raw rows in `data/run/inject_*.jsonl`).
**5 were found and all 5 passed the cheap gates.**

| Fake planets | Planted | Found | Passed gates |
|---|---|---|---|
| 1-2 Earth radii, under 5 days | 1 | 0 | 0 |
| 1-2 Earth radii, 5-30 days | 3 | 1 | 1 |
| 2-4 Earth radii, under 5 days | 2 | 2 | 2 |
| 2-4 Earth radii, 5-30 days | 2 | 2 | 2 |

Only 8 fakes (time box), so each number is rough. The misses were all Earth-size (1-2 Earth radii).

## What a negative here means (and doesn't)

No strong, clean, new repeating dip below 100 days in these 40 stars' TESS data at the frozen cutoffs. Earth-size
planets, long periods and strongly spotted stars can still hide. Per-star results are in the shared verdicts table,
sample `gdwarfs-south-cvz-s4e` (run ids in `provenance.json`).

## Files

- `data/sample.csv` (40 searched), `data/slice4_remaining.csv` (38 queued)
- `data/run/search_*.jsonl`, `search_inv_*.jsonl` (search peaks, real and upside-down), `triage*.jsonl` (gates),
  `inject_*.jsonl` (fakes)
- `data/numbers.json`, `data/injections.json`, `data/toi_in_sample.csv`, `data/ctoi_in_sample.csv` (both empty)
- `scripts/` (copied from the slice 4c batch; sample name changed and gates moved to `periodic_gates_v6`):
  `prefetch.py` -> `srch.py K 4` -> `triage.py run` -> `analyse.py run . --record`; `inject_run.py K 4 2 32` ->
  `record_inject.py run injections.json --record`. All run from `data/` with `TT_MODEL` set. `srch_list.py` re-runs
  single stars if a worker stalls (not needed here).
- Light curves are not stored here; re-fetch with `scripts/prefetch.py` (shared cache).
