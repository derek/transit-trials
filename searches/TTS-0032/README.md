# Planets around Sun-like stars in the southern continuous-viewing zone, slice 3 last part (clean negative)

**In plain words:** this batch finishes slice 3 of the Sun-like stars that TESS watches almost non-stop near the
south ecliptic pole, and starts slice 4. We searched 40 stars for small, regular dips a planet would make. Every
strong signal was either already flagged by NASA's own pipeline, a copy of a stronger signal, or failed the cheap
light-curve checks. **No new planet candidate.**

Run 27 November 2026 by Claude (model `claude-opus-5-5`) for Derek, as an hourly search. Earlier parts of slice 3:
[`../gdwarf-south-cvz-s3-2026-11-27/`](../gdwarf-south-cvz-s3-2026-11-27/) (PR #56, first 60) and
[`../gdwarf-south-cvz-s3b-2026-11-27/`](../gdwarf-south-cvz-s3b-2026-11-27/) (PR #60, next 40).

## What was searched

| | |
|---|---|
| Sample | 40 stars (`data/sample.csv`): the last 30 of slice 3 (`data/rest30.csv`, queued by PR #60) plus rows 261-270 of `../gdwarf-south-cvz-2026-11-26/data/not_yet_searched.csv` (first 10 of slice 4). Same 637-star sample: TIC dwarfs 5,300-6,000 K, T mag < 11, within 10° of the south ecliptic pole |
| Still to do | rows 271-508 of `not_yet_searched.csv` (238 stars, `data/slice4_remaining.csv`), back in the hourly queue |
| Overlap with other runs | 9 of the 40 had rows in the verdicts table, all from the single-dip search (a different test); none had a repeating-dip search |
| Data | TESS-SPOC full-frame light curves through the shared cache (`lccache`); no download or search errors, nothing unmeasured |
| Method | shared toolkit `tools/transit` at main `5b1ebea`, periods 0.5-100 days; gates `calibration/periodic_gates_v5.yaml` (unchanged); signals that reuse a stronger signal's dips (`dup_of`) are counted as copies |
| Known-object lists | TOI list fetched 2026-11-27T03:08:43Z (one TOI on these stars, `data/toi_in_sample.csv`; no CTOI), SPOC TCE table from the shared cache; period ratios n/m up to 10 |

## What happened (numbers from `data/numbers.json`, `data/injections.json`, `data/toi_recovery.csv`)

1. **Noise baseline (upside-down null, same 40 stars):** 260 upside-down peaks vetted. The best one that passed every
   other gate scored SDE 11.65 (all-data score, TIC 260653806 at 12.9 d), below the frozen cutoff of 14.86; none
   passed on the per-season score. So **the frozen cutoffs (12.0 / 14.86) stand** for this batch.
2. **Above the cutoff:** 24 signals on 9 stars. 13 match a SPOC TCE (NASA's pipeline already flagged them; 5 stars,
   including the 0.689-day signal on TIC 29924856), 7 are copies of a stronger signal, **4 are new, and 0 of those
   passed the cheap gates**:
   - TIC 38942483 at 79.8 d: one single event carries the signal (fails the one-event check).
   - TIC 300243406 at 0.525 d: only 33 ppm deep, too weak once the noise is measured properly (fails the signal-to-noise check).
   - TIC 350620345 at 59.9 d and 75.2 d: this star already has a NASA-flagged signal near 99.5 d; the 59.9-d one fails
     the flatness check (the star varies between dips), the 75.2-d one fails the secondary-eclipse check.
3. **Known TESS candidates:** TOI-2327.01 (TIC 177308364, 82.8 d, planet candidate) is on these stars and was **not
   found** above the cutoff (no peak within 1% of its period, or half or double). With only a few transits in the data
   at this period, this is the known weakness of the search for long periods.

## Fake planets (how much this search can see)

8 fake planets (1-4 Earth radii, periods 0.5-30 days, random stars of this batch) were planted in these same light
curves and searched and vetted exactly like the real data (`data/injections.json`, raw rows in `data/run/inject_*.jsonl`).
**7 were found and 6 of those passed the cheap gates** (the other failed the secondary-eclipse check).

| Fake planets | Planted | Found | Passed gates |
|---|---|---|---|
| 1-2 Earth radii, under 5 days | 4 | 4 | 3 |
| 1-2 Earth radii, 5-30 days | 3 | 2 | 2 |
| 2-4 Earth radii, under 5 days | 1 | 1 | 1 |
| 2-4 Earth radii, 5-30 days | 0 | 0 | 0 |

Only 8 fakes (time box), so each number is rough; slice 3 now has 44 fakes across PRs #56, #60 and this one.

## What a negative here means (and doesn't)

No strong, clean, new repeating dip below 100 days in these 40 stars' TESS data at the frozen cutoffs. Long periods
(the missed 82.8-d TOI) and strongly spotted stars are where this search is weakest. Per-star results are in the shared
verdicts table, sample `gdwarfs-south-cvz-s3c` (run ids in `provenance.json`).

## Files

- `data/sample.csv` (40 searched), `data/rest30.csv`, `data/slice4_remaining.csv` (238 queued)
- `data/run/search_*.jsonl`, `search_inv_*.jsonl` (search peaks, real and upside-down), `triage*.jsonl` (gates),
  `inject_*.jsonl` (fakes)
- `data/numbers.json`, `data/injections.json`, `data/toi_in_sample.csv`, `data/toi_recovery.csv`
- `scripts/` (copied from slice 3b, sample name changed): `prefetch.py` -> `srch.py K 4` -> `triage.py run` ->
  `analyse.py run . --record`; `inject_run.py K 4 2 29` -> `record_inject.py run injections.json --record`;
  `toi_recovery.py run toi_recovery.csv`. All run from `data/` with `TT_MODEL` set.
- Light curves are not stored here; re-fetch with `scripts/prefetch.py` (shared cache).
