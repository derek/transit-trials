# TTS-0258: The Swarm Method catalogue (results of the TTS-0254 groundwork)

**Result: 50 groups of two Gaia sources side by side, each a multiple (8 of them turned out to be on an older list, see TTS-0262; 42 are on none of the four). 13 hold in every cheap test we ran, 19 are doubtful, 18 are not settled. All stay Unconfirmed signals.** The 150 arcsec ring finds 228 pairs on the real sky against 3.2 per shifted sky (2.8 of those beyond 30 arcsec, against 38 real), and recovers Swarm with its far group (114 arcsec, sideways speed gap 0.53 km/s against a limit of 2.7). Our own refit of the 100 stars gave 59 orbits recovered, 28 trend only, 2 nothing beyond a straight line, 11 not measured (Gaia published no per-visit positions for them).

The method, the 50 catalogue ids (`SWM-001` to `SWM-050`) and the star counts for each group are in [SWARM_METHOD.md](SWARM_METHOD.md); the table is also `data/swarm_catalog.csv`.

## Things to know before trusting a count
- Two rules were added after seeing results, both applied to every star: a "trend only" label for fits that run off past 1.5 times the data span (motivated by Gaia 1136299607511249920), and merging Gaia's acceleration/jerk rows into a star's orbit row (motivated by SWM-002). Details in SWARM_METHOD.md.
- SWM-002 (the pair picked for a deeper dive) marginally fails the 3D bound test (1.58 against 1.42 km/s), so it is graded doubtful, not holding.
- The rpinho pair (SWM-009) is unlisted but fails the 3D bound and velocity-contamination tests.
- Counts are bodies found by wobble and velocity, not stars seen in images.

## What is here
- The 150 arcsec pairing (`../TTS-0254/scripts/s02_wide.py`, real sky in `../TTS-0254/data/wide_real.json`) and the refit script (`../TTS-0254/scripts/s03_refit.py`) are in [TTS-0254](../TTS-0254/README.md); the 12 controls (`data/wide_control_*.json`) and refit results (`data/refit/`) are here. Tested on Gaia 2499706288084200832: ours 306.94 d, Gaia 306.99 d.
- `scripts/s04_catalog.py`, `scripts/s05_pair_tests.py`: star counts and pair tests; `data/swarm_catalog.json|csv`, `data/pair_tests.json`.
- Workflow `.github/workflows/tts0254-refit.yml` ran the refits and controls (optional `stars` input).

Method and first results: [TTS-0251](../TTS-0251/README.md). Write-up by Claude (Sonnet 5.5).

## Suggested test improvements
- Add an image-based or high-contrast check (adaptive optics, Gaia RUWE per component) so counts become stars seen, not bodies inferred.
- Refit the 11 stars with no per-visit positions from another source, or mark groups containing them as capped.
- Pre-declare the trend and merge rules before the next run instead of adding them after.
- Use a control that keeps the star's brightness and distance, not only a shifted sky.

Hunch: none this run.
