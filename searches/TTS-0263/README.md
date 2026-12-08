# TTS-0263: 24 old flatness-only discards judged again on the newest cutoffs (all still ruled out)

**Result: no candidate. All 24 re-judged signals (17 stars) still fail the flatness test, most by a wide margin.**
The closest are 3.5, 4.5 and 5.5 against a limit of 3; the one that failed *only* that test, TIC 437707246 at 0.7286 d,
scores 71. 6 more old signals (4 stars) could not be re-judged and are **unmeasured**, not passed. Run 8 Dec 2026,
2:37-3:30 PM Pacific, hourly re-run slot (queue file Q-0008). Written by Claude (`claude-sonnet-5-5`).

## What this was
Past hunts threw out signals whose only failed test was the flatness test `G1_oot` ("is the light flat between the
dips?"). The toolkit has loosened that test since (DIPLO 0.8.0), so these were the oldest discards that might now
survive. Q-0008 lists 28 such signals on 22 stars from TTS-0126, 0129, 0130, 0132, 0133, 0134, 0139, 0142, 0146, 0149
and 0200. One of them (TIC 178534327) was already settled in [TTS-0234](../TTS-0234/README.md), so 30 signals on 21
stars were in scope here.

## How
- Newest official DIPLO at run time: **0.17.0**, release commit `bbeb77b7d475a66dd27d751005e67b4a0cf7ec26`
  (`hunt_diplo.py show`, source `pypi-latest`; the pin is 0.15.0). Cutoffs: frozen `periodic_gates_v11`.
- **No new search was run.** The saved search peaks of each old search (`searches/TTS-0126` ... `TTS-0149` `data/search.jsonl.gz`,
  and the upside-down copies `search_inv.jsonl.gz`) were vetted again with every cheap test (`pipeline.triage_star`,
  `scripts/rerun.py`), real and upside-down alike. The old and new numbers are in `data/old_vs_new.csv`.
- No outside server was needed for the peaks; light curves for the tests came from the shared cache.
- Verdict rows: 30 (`vet.oot_chi2`, run `2026-12-08_Q-0008-rerun-v11_9ae247`); `scripts/record.py`. The old rows stay as
  the record of the old method.

## Result, star by star
- 24 signals on 17 stars: every one fails `G1_oot` again. Other tests also failed: the mirror test (the same rhythm is as
  strong upside down, as a smooth wave would be) 16 times, "already a NASA detection (TCE)" 11 times, "on a known
  TOI/CTOI" once, the seasons test 2, size 2, duration 2, SNR 1.
- TIC 437707246 at 0.72863 d (from TTS-0133) is the only one that fails nothing else: SDE 16.7, flatness 71.0 against 3,
  so the 10% leftover rule cannot rescue it. Ruled out.
- Upside-down run: 17 stars, 0 upside-down signals passed every other test, so the cutoffs stay at the frozen 12.0 and
  14.86 (`pipeline.null_cutoffs`). This is the star-by-star check of these stars only, not a new sample null.

## Unmeasured (6 signals, 4 stars)
- TIC 6418456, 159503663 and 245763892 (TTS-0142): that search saved no search peaks (only deep-test outputs), so
  there is nothing to re-judge without a new search.
- TIC 191489289 (TTS-0200, three signals near 0.623 d): the archive gave "no light curve" when re-tried; the shared cache
  has no copy. A second source (QLP) was not tried in this run.
These go back to the queue (new file) with the reason.

## Caveats
- No planted fakes were run (nothing was searched again), so this says nothing new about sensitivity.
- Peaks were judged on the old search's cleaning and settings; only the cutoffs changed.
- TRICERATOPS was not run (rule 5, and nothing survived to need it): **unmeasured**.

## Suggested test improvements
none.
