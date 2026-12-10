# TTS-0282: Giant-sized dips on 43 stars with one TESS-SPOC sector (Q-0126, slice 2)

**Result: no candidate, and the search could not have found one. A star with a single TESS-SPOC sector can never pass the "dips seen in two seasons" test (G1_seasons), so all 60 planted giant fakes failed it (0 of 60 passed, 95% range under 6%). The negative is *unmeasured*, not a pass.** No real signal passed the cheap tests either: 13 signals on the 43 stars, 0 passed.

## Idea and prediction (written before the run)
Giant planets (about 0.5% deep or more) are the signal DIPLO keeps best. **Prediction:** mostly nothing; a "none" counts only as far as planted giants come back; stars where the fakes mostly fail are unmeasured. (The prediction did not allow for the one-sector effect below.)

## What was done (`scripts/`, `data/`)
1. **Sample.** The pool stars of slice 1's four sky boxes that slice 1 did not read (TIC dwarfs, Tmag 10-12.5). TESS-SPOC sectors counted for the first 160 plus the 54 SPOC stars of slice 1's pool: 43 have exactly one SPOC sector (`data/sample.csv`, `data/pool_sectors.csv`). `tools/prefilter.py`: 0 on a published list, so 43 searched. None is in an earlier search's data folder (grep of `searches/`).
2. **Search:** `pipeline.search_star`, real and upside-down, then `periodic_gates_v11` on every peak with SDE 8 or more (`search*.jsonl`, `triage*.jsonl`).
3. **Cutoffs from the upside-down run** (`data/numbers.json`): coherent 14.86, semi-coherent 12.0 (both are the floors); 0 upside-down signals passed every other test.
4. **Planted fakes:** 60 giants (8-15 Earth radii, 0.5-50 d) in these stars' own curves (`data/inject_all.jsonl`).
Toolkit: DIPLO 0.17.2, release commit `a58856ff74b462c035cce13fadcdd8be1f384814` (`hunt_diplo.py show`, source `pypi-latest`). TRICERATOPS not run (runbook rule 5); nothing needed it.

## Results
- Real signals: 13 rows on the 43 stars (`data/triage.jsonl`); every one fails G1_seasons and at least one other test. The strongest, TIC 285247202 at 0.57 d (SDE 16.1, above the 12.0 cutoff; TIC 282072748 at 13.84 d, SDE 15.9, is the other one above it, failing six tests), also fails the secondary-eclipse and flatness tests. None is a lead.
- **Planted giants:** the search found 38 of 60 (63%, 95% range 51-74%); **0 of 60 passed every cheap test** (under 6%); all 38 found fakes fail G1_seasons, and 25 of them fail only that and the giant-size test G3. Source `data/inject_all.jsonl`.
- So for one-sector stars the test is structurally unreachable. Verdict rows are *unmeasured* for all 43 stars.

## Hunch
Hunch: none this run (the one-sector effect is a measured result, listed below as a finding).

## Suggested test improvements
- **G1_seasons cannot pass with one TESS-SPOC sector** (finding F-0022). Evidence: 0 of 60 planted giants passed, 38 found and all 38 failed it (`data/inject_all.jsonl`). Sureness: likely (clear cause, a single hunt, 60 trials). Cost of relaxing it for one-sector stars: not measured.

Sample caveat: stars come from four sky boxes only, not a uniform sample of the sky.
