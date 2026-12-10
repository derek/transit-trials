# TTS-0302: 4 old flatness-only discards searched again from scratch (all still ruled out)

**Result: no candidate. Fresh searches of all 4 stars found strong rhythms, but every top signal fails the flatness
test by a wide margin (scores 3.1 to 294 against a limit of 3), and none passed the other cheap tests either.** The
prediction (a signal that fails only flatness) was **not met**. Run 9 Dec 2026, 5:38-5:50 PM Pacific, hourly slot (queue file
Q-0118). Written by Claude (`claude-sonnet-5-5`).

## Prediction (written before the run)
If the old dips were real transit-like signals, at least one star would show a strong peak near its old period that
fails only flatness. Anything with no light curve or no peak would be *unmeasured*, never a pass.

## What this was
TTS-0263 re-judged old flatness-only discards but could not touch these 4 stars: TIC 6418456, 159503663 and 245763892
(from the TTS-0142 sample of dwarf stars) saved no search peaks, and TIC 191489289 (TTS-0200) had no NASA light curve.
Here each star is searched again from scratch.

## How
- Newest official DIPLO at run time: **0.19.0**, release commit `33da86b16acb87b0b2c029f883cd899209db3e63`
  (`hunt_diplo.py show`, source `pypi-latest`; pin is 0.17.2). Cutoffs: `periodic_gates_v12`, the newest shipped
  (not in this repository's `calibration/` yet; it comes with DIPLO 0.19.0).
- Light curves: NASA TESS-SPOC for 3 stars; for TIC 191489289, which has none, the **second archive QLP** answered
  (22,377 good points). Search 0.2-15 d (`scripts/s02_search.py`), real and upside down (same steps), then the cheap
  tests on the top 5 peaks of each (`scripts/s05_gates.py`, `data/gates_v12.json`, `data/gates.log`).
- Planted fakes: 6 per star, 1-4 Earth radii (plus one 6.1-day), on 0.5-6.1 day orbits (`data/search.jsonl`, mode `fake0..5`).
- 20 verdict rows (`vet.oot_chi2`, run `2026-12-10_Q-0118-fresh-search_57872d`); table `data/new_peaks.csv`.

## Result, star by star
| Star | Old signal | Fresh search, strongest peak | Fails |
|---|---|---|---|
| TIC 6418456 | 0.9018 d, flatness 9.4 | 0.9022 d, score 16.1 (found again) | flatness 7.8, seasons |
| TIC 159503663 | 0.2680 d, flatness 277 | 0.2689 d, score 102 (found again) | flatness 150, already a NASA detection (TCE), seasons |
| TIC 245763892 | 0.5347 d, flatness 20 | 0.2043 d, score 17.4; **no peak near 0.5347 d in the top 5** | SNR 4.9 (limit 7), flatness 4.4, seasons |
| TIC 191489289 | 0.6226-0.6254 d, flatness 72-83 | 0.2082 d (about 1/3 of the old period), score 46.7 | flatness 31.6, seasons |

- 20 real peaks (4 stars x 5): 0 pass; the closest to the flatness limit is 3.07 (TIC 6418456, 5.709 d), which
  also fails the search-score cutoff (9.6 against 14.86) and the single-dip test.
- Upside-down run: 20 peaks, 0 pass any test set. The cutoffs stay as shipped.
- Planted fakes found again at their period (top 5 peaks): **18 of 24** (95% range 55-88%). All 18 on the 3 stars with a quiet curve
  (6 of 6 each); **0 of 6 on TIC 191489289**, whose strong 0.208 d wave swamps the search. For that star a clean
  negative for small planets is **unmeasured**.
- TRICERATOPS not run (rule 5; nothing survived): **unmeasured**.

## Caveats
- Search-peak scores here are DIPLO's own peak statistic, not a vetting verdict; periods above 15 d were not searched.
- TIC 245763892's old 0.5347 d signal was not among the top 5 peaks, so it is *not recovered* (not proof it is absent).

## Hunch
Hunch: none this run.

## Suggested test improvements
none.
