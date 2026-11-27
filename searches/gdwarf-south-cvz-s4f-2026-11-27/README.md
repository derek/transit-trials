# Planets around Sun-like stars in the southern continuous-viewing zone, slice 4 last batch (clean negative)

**In plain words:** we searched the last 38 Sun-like stars of our southern sample (stars TESS watches almost
non-stop near the south ecliptic pole) for small, regular dips a planet would make. 18 new signals stood out from
the noise, and every one failed a cheap light-curve check. **No new planet candidate.** This finishes the
637-star southern Sun-like sample.

Run 27 November 2026 by Claude (model `claude-opus-5-5`) for Derek, as an hourly search. Previous batch:
`searches/gdwarf-south-cvz-s4e-2026-11-27/` (PR #76).

## What was searched

| | |
|---|---|
| Sample | 38 stars (`data/sample.csv`): rows 471-508 of `../gdwarf-south-cvz-2026-11-26/data/not_yet_searched.csv` (= PR #76's `slice4_remaining.csv`). Same 637-star sample: TIC dwarfs 5,300-6,000 K, T mag < 11, within 10° of the south ecliptic pole |
| Still to do | nothing: this was the last batch of the sample |
| Overlap with other runs | 5 of the 38 had rows in the verdicts table, all from the single-dip search (a different test); none had a repeating-dip search |
| Data | TESS-SPOC full-frame light curves through the shared cache (`lccache`); no search errors, nothing unmeasured |
| Method | shared toolkit `tools/transit` at main `c3b267f` (no tool or cutoff change since), periods 0.5-100 days; gates `calibration/periodic_gates_v6.yaml` (frozen, unchanged; search cutoffs 12.0 / 14.86); signals that reuse a stronger signal's dips (`dup_of`) count as copies |
| Known-object lists | TOI list fetched 2026-11-27T03:08:43Z and CTOI list fetched 2026-11-27T03:27:41Z: no TOI or CTOI on these 38 stars (`data/toi_in_sample.csv`, `data/ctoi_in_sample.csv` are empty). SPOC TCE table from the shared cache; period ratios n/m up to 10 |

## What happened (numbers from `data/numbers.json`, `data/injections.json`)

1. **Noise baseline (upside-down null, same 38 stars):** 254 upside-down peaks vetted. The best one that passed every
   other gate scored SDE 9.56 (all-data score, TIC 349965365 at 32.5 d), well below the frozen cutoff of 14.86; none
   passed on the per-season score. So **the frozen cutoffs (12.0 / 14.86) stand** for this batch.
2. **Above the cutoff:** 48 signals on 11 stars. 9 match a SPOC TCE (NASA's pipeline already flagged them, on
   TIC 141545037 at 0.588 d and TIC 350443140 near 100 d), 21 are copies of a stronger signal, **18 are new, and 0
   of those passed the cheap gates**. First failures: only one dip really seen 7, wavy light between the dips
   (flatness check) 7, a second eclipse 2, odd/even dips differ 1, dip not really a dip 1. The notable ones:
   - TIC 350345533, 5.76 d, 0.15% deep, strongest new signal (SDE 21.8): the star's own brightness wobbles with a
     5.76-day period (starspots turning with the star), so the "dip" is the spot pattern. It also fails the flatness
     and duration checks.
   - TIC 29779127, 0.742 d, 135 ppm (SDE 46-49): the light between dips is very wavy (flatness value 169 vs < 3) and
     the dip lasts too long for a planet this close in; the star has a ~6.2-day spin pattern and many signals at
     multiples of 0.742 d. Most likely the star's own variability (or a faint neighbour), not a planet.
   - Five stars (TIC 140600147, 142017826, 350443172, 350443140, 140760614) give signals at 98-100 days, the ~100-day
     instrument pattern earlier runs saw in this part of the sky; they fail the one-dip, flatness or second-eclipse
     checks.

## Fake planets (how much this search can see)

8 fake planets (1-4 Earth radii, periods 0.5-30 days, random stars of this batch, seed 42) were planted in these same
light curves and searched and vetted exactly like the real data (`data/injections.json`, raw rows in
`data/run/inject_*.jsonl`). **7 were found and 5 of those passed the cheap gates** (the other 2 failed the flatness
check).

| Fake planets | Planted | Found | Passed gates |
|---|---|---|---|
| 1-2 Earth radii, under 5 days | 3 | 3 | 2 |
| 1-2 Earth radii, 5-30 days | 1 | 0 | 0 |
| 2-4 Earth radii, under 5 days | 1 | 1 | 1 |
| 2-4 Earth radii, 5-30 days | 3 | 3 | 2 |

Only 8 fakes (time box), so each number is rough.

## What a negative here means (and doesn't)

No strong, clean, new repeating dip below 100 days in these 38 stars' TESS data at the frozen cutoffs. Earth-size
planets on longer orbits, periods above 100 days and strongly spotted stars can still hide. Per-star results are in the
shared verdicts table, sample `gdwarfs-south-cvz-s4f` (run ids in `provenance.json`).

## Files

- `data/sample.csv` (38 searched), `data/toi_in_sample.csv`, `data/ctoi_in_sample.csv` (both empty)
- `data/run/search_*.jsonl`, `search_inv_*.jsonl` (search peaks, real and upside-down), `triage*.jsonl` (gates),
  `inject_*.jsonl` (fakes)
- `data/numbers.json`, `data/injections.json`
- `scripts/` (copied from the slice 4e batch, sample name changed): `prefetch.py` -> `srch.py K 4` -> `triage.py run`
  -> `analyse.py run . --record`; `inject_run.py K 4 2 42` -> `record_inject.py run injections.json --record`.
  All run from `data/` with `TT_MODEL` set. `srch_list.py` re-runs single stars if a worker stalls (not needed here).
- Light curves are not stored here; re-fetch with `scripts/prefetch.py` (shared cache).
