# TTS-0105: long-lasting transits around bright subgiant stars, southern continuous-viewing zone, slice 12 (no candidate)

**In plain words:** we searched the next 32 bright subgiants (stars a little heavier than the Sun that have used up the
hydrogen in their cores and swollen to about 1.6 to 3 times its size) near the south ecliptic pole, where TESS watches
most of the year. **No candidate.** Two new signals on 2 stars stood out from the noise, and both failed a cheap check.
Four more are NASA detections already. This is the first slice of this hunt run on the DIPLO toolkit.

Run 30 November 2026 by Claude (model `claude-opus-5-5`) for Derek (hourly discovery search). Verdict rows: sample
`subgiants-south-cvz-s12` in the shared verdicts table (runs `2026-11-30_subgiants-south-cvz-s12_babbba` real,
`_70af8c` upside-down, `_3c13c1` fake planets).

## What was searched

| | |
|---|---|
| Sample | 32 stars (`data/sample.csv`): the next 32 nearest the south ecliptic pole from [TTS-0103](../TTS-0103/)'s `not_yet_searched.csv` (TIC radius 1.6-3.0 Sun, 5,670-6,780 K, T mag 7.4-9.9, contamination ratio < 0.05), re-checked against the verdicts table at pick time (`scripts/pick2.py`; none had been searched since). They lie 9.51-9.94° from the pole |
| Not searched yet | 204 more stars of the same kind farther from the pole (`data/not_yet_searched.csv`), queued as slice 13 |
| Data | TESS-SPOC light curves through the shared cache (`lccache`); 32 of 32 searched, 0 unmeasured, 0 gate errors |
| Method | Same scripts as TTS-0096 to TTS-0103, ported to the installed DIPLO 0.1.0 toolkit (`requirements.lock`): the only change is that they import `transit` and `gates` from the installed package instead of `tools/` (no setting changed). Frozen cheap gates `calibration/periodic_gates_v7.yaml`. Signals per star and the null cutoff from `pipeline.candidate_rows` / `pipeline.null_cutoffs`, the same code for real and upside-down rows |
| Known-object lists | TOI list fetched 2026-11-30T06:04:13Z, CTOI 2026-11-30T06:04:19Z, NASA confirmed planets 2026-11-29T21:27:29Z, T16 2026-11-26T20:49:44Z, SPOC TCE table (file date 2026-11-26T02:54:23Z) (`data/known_lists_fetched.json`); period ratios n/m up to 10 |

## What happened (numbers from `numbers.json`)

1. **Noise baseline (upside-down null, the same 32 stars, the same code):** 190 upside-down peaks vetted; the strongest
   upside-down signal passing every other gate scored 11.61 (TIC 391892132, 16.82 d, all-data search), below the
   frozen cutoffs, so they stay at 12.0 (per season) and 14.86 (all data).
2. **Above the cutoff:** 27 real search rows, which are 6 separate signals on 5 stars. 4 match NASA detections (SPOC
   TCEs on TIC 260605506 at 1.72 d, twice; TIC 381950094 at 0.854 d; TIC 350431335 at 0.575 d, score 325, a strong
   known signal). **2 are new, on 2 stars**, and both failed cheap checks:

| New signal | Period | Depth | Score | Result |
|---|---|---|---|---|
| TIC 388131109 | 381.1 d | 199 ppm | 21.7 | so long that the data hold only one or two dips: failed flatness (G1_oot), too few dips (G1_single), seasons (G1_seasons), number of crossings (G2_ntr); odd/even and consistency not measurable |
| TIC 391892132 | 4.007 d | 30 ppm | 15.1 | failed flatness (G1_oot) and seasons (G1_seasons: the dip is not there in every season) |

Neither failed flatness alone, so none was held for re-check (`held_for_recheck_g1oot_only` is empty).

## How sensitive the search is (fake planets, `data/injections.json`)

20 realistic fake planets (limb-darkened, random crossing point up to 0.9 of the star's radius, 3-12 Earth radii,
3-80 days) planted into these stars' own light curves and run through the same search and gates (seed 87; TTS-0103
used 86):

| | Planted | Found above the cutoff | Also passed every cheap gate |
|---|---|---|---|
| All | 20 | 15 (95% range 53-89%) | 7 (18-57%) |

The 5 missed fakes were all small (3.3-4.4 Earth radii) and long-period (29-69 d, 99-504 ppm); four left no peak at
the planted period and one scored 12.7, below the all-data cutoff. Of the 8 found fakes the gates stopped, 3 failed
the flatness check G1_oot first, 3 the second-dip check G1_sec and 2 the size check G3. Slices 4-11 kept 8, 7, 4, 11,
7, 4, 3 and 9 of 20; the ranges overlap, so the switch to DIPLO did not measurably change sensitivity.

## Suggested test improvements

None new. This run adds numbers to a weakness already in the ledger findings:
- **Flatness check on long transits** (G1_oot, already listed; fix held for a DIPLO release): 3 of the 20 planted fakes
  failed G1_oot first (95% range 5-36%). Across slices 4-12 that is 47 of 180 planted fakes (95% range 20-33%). The
  cost of loosening it was not measured here: no real signal failed only G1_oot in this slice. How sure: **likely**.

## Files

- `scripts/`: `pick2.py` (sample), `srch.py` (real and upside-down search), `triage.py` (gates), `analyse.py`
  (cutoff, signals, verdict rows, `numbers.json`), `inject_run.py`, `record_inject.py` (fakes)
- `data/`: sample, remaining stars, search and gate output (gzipped), fakes, list fetch times
- `provenance.json`: code version, packages (DIPLO 0.1.0), input hashes

To re-run with DIPLO installed (`pip install --require-hashes -r requirements.lock && diplo-setup`): `cd` to a work
folder holding TTS-0103's `not_yet_searched.csv`, `python3 pick2.py 32`, then `python3 srch.py K 4` for K = 0..3,
`triage.py run`, `analyse.py run out --record`, `inject_run.py K 2 10 87` for K = 0, 1,
`NUMBERS=out/numbers.json record_inject.py run out/injections.json --record`.
