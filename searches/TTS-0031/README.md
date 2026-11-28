# Planets around Sun-like stars in the southern continuous-viewing zone, slice 3 remainder (clean negative)

**In plain words:** this batch continues slice 3 of the Sun-like stars that TESS watches almost non-stop near the
south ecliptic pole. We searched 40 more of them for small, regular dips a planet would make. Every strong signal
was either already flagged by NASA's own pipeline, a copy of a stronger signal, or failed the cheap light-curve
checks. **No new planet candidate.**

Run 27 November 2026 by Claude (model `claude-opus-5-5`) for Derek, as an hourly search. The first 60 stars of
slice 3 are in [`../gdwarf-south-cvz-s3-2026-11-27/`](../gdwarf-south-cvz-s3-2026-11-27/) (PR #56); slices 1-2 in
[`../gdwarf-south-cvz-2026-11-26/`](../gdwarf-south-cvz-2026-11-26/) and
[`../gdwarf-south-cvz-s2-2026-11-26/`](../gdwarf-south-cvz-s2-2026-11-26/).

## What was searched

| | |
|---|---|
| Planned | the 70 slice-3 stars left over by PR #56 (`data/planned_rest70.csv`; same 637-star sample: TIC dwarfs 5,300-6,000 K, T mag < 11, within 10° of the south ecliptic pole) |
| Searched | **the first 40** (`data/sample.csv`), ~1.5 min per star per process (real + upside-down) on 4 cores. The last 30 (`data/not_searched_rest.csv`) go back to the hourly queue; nothing was recorded for them |
| Overlap with other runs | 15 of the 40 had a `search.screened` row in the verdicts table, from the single-dip search (a different test); none had a repeating-dip search |
| Data | TESS-SPOC full-frame light curves through the shared cache (`lccache`); no download or search errors, nothing unmeasured |
| Method | shared toolkit `tools/transit` at main `e3065c6`, periods 0.5-100 days; gates `calibration/periodic_gates_v5.yaml` (unchanged); signals that reuse a stronger signal's dips (`dup_of`) are counted as copies |
| Known-object lists | TOI list fetched 2026-11-27T03:08:37Z (no TOI on these 40 stars), SPOC TCE table from the shared cache; period ratios n/m up to 10 |

## What happened (numbers from `data/numbers.json` and `data/injections.json`)

1. **Noise baseline (upside-down null, same 40 stars):** 299 upside-down peaks vetted. The best one that passed every
   other gate scored SDE 12.71 (all-data score, TIC 140892373 at 25.7 d), below the frozen cutoff of 14.86, and none
   passed on the per-season score. So **the frozen cutoffs (12.0 / 14.86) stand** for this batch.
2. **Above the cutoff:** 58 signals on 11 stars. 26 match a SPOC TCE (NASA's pipeline already flagged them; 5 stars),
   20 are copies of a stronger signal, **12 are new, and 0 of those passed the cheap gates**:
   - 9 failed the flatness check (light between the dips is not flat: the star itself varies). The deepest,
     TIC 293273183 at 7.000 d (0.3% deep), sits on a star whose brightness swings by about ±3% every few days
     (spin period ~3.2 d); folded raw data show no dip, so the "dip" is left over from removing that variation.
   - 2 failed the secondary-eclipse check (TIC 167724589 at 0.541 d, twice).
   - 1 failed the single-event check (TIC 55650170 at 96.8 d: one event carries the signal).
3. **Known TESS candidates:** none on these 40 stars, so no TOI recovery check this time.

## Fake planets (how much this search can see)

12 fake planets (1-4 Earth radii, periods 0.5-30 days, random stars of this batch) were planted in these same light
curves and searched and vetted exactly like the real data (`data/injections.json`, raw rows in `data/run/inject_*.jsonl`).
**10 were found and 9 of those passed the cheap gates** (the other failed the odd/even check).

| Fake planets | Planted | Found | Passed gates |
|---|---|---|---|
| 1-2 Earth radii, under 5 days | 6 | 5 | 4 |
| 1-2 Earth radii, 5-30 days | 1 | 0 | 0 |
| 2-4 Earth radii, under 5 days | 1 | 1 | 1 |
| 2-4 Earth radii, 5-30 days | 4 | 4 | 4 |

Only 12 fakes, so each number is rough; together with PR #56's 24 fakes slice 3 has 36.

## What a negative here means (and doesn't)

No strong, clean, new repeating dip below 100 days in these 40 stars' TESS data at the frozen cutoffs. Strongly
spotted stars (like TIC 293273183) are where this search is weakest: the flatness check throws out anything found
on them. Per-star results are in the shared verdicts table, sample `gdwarfs-south-cvz-s3b` (run ids in
`provenance.json`).

## Files

- `data/sample.csv` (40 searched), `data/planned_rest70.csv`, `data/not_searched_rest.csv` (30 queued)
- `data/run/search_*.jsonl`, `search_inv_*.jsonl` (search peaks, real and upside-down), `triage*.jsonl` (gates),
  `inject_*.jsonl` (fakes)
- `data/numbers.json`, `data/injections.json`, `data/toi_in_sample.csv` (empty: no TOI on these stars)
- `scripts/` (copied from slice 3, sample name changed): `prefetch.py` -> `srch.py K 4` -> `triage.py run` ->
  `analyse.py run . --record`; `inject_run.py K 4 3 28` -> `record_inject.py run injections.json --record`
- Light curves are not stored here; re-fetch with `scripts/prefetch.py` (shared cache).
