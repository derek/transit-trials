# TTS-0291: Fragile pairs step 2, do wide pairs run short at large separation?

(Hunt number: the frozen PLAN.md says Q-0132; that number was taken by another hunt at merge time, so this one is Q-0133.)

**Result: no lead and no limit. The Gaia DR4 wide-pair counts fall off faster with separation than a single power law broken up by ordinary stars and the Galactic tide can explain (p under 0.002, the model's fit statistic is 126 against 11 for the worst 5% of simulated datasets). Adding compact dark objects of 100 solar masses or more at about 10% to 30% of the dark matter fits the counts (statistic 10 to 15). But so does a plain steepening of the starting distribution beyond about 20,000 AU with ordinary stars only (statistic 3), so the counts cannot tell the two apart. By our frozen rule that is not a shortage lead and the dark-object numbers are not a limit.** Nothing here says dark matter was found.

## What this is (plain words)
Very wide pairs of stars are fragile: passing stars, the Galactic tide, or dense dark objects can pull them apart. We took the 10,937 clean DR4 pairs from the pilot ([TTS-0286](../TTS-0286/README.md)) between 3,000 and 100,000 AU, counted them in six equal steps of separation, simulated how many ordinary disruption leaves (starting from a power-law spread of separations), and asked whether the widest pairs are scarcer than that. The plan was frozen before the comparison ([PLAN.md](PLAN.md), hash in [HASHES.txt](HASHES.txt)).

## 1. The counts (DR4, hidden partners dropped, 95% Poisson ranges, not yet corrected for completeness)
| Separation (AU) | 3,000-5,477 | 5,477-10,000 | 10,000-17,321 | 17,321-30,000 | 30,000-54,772 | 54,772-100,000 |
|---|---|---|---|---|---|---|
| Pairs | 4,510 | 2,993 | 1,689 | 1,008 | 548 | 189 |
| Model (stars + tide, one slope) | 4,743 | 2,710 | 1,571 | 972 | 619 | 325 |
| Misfit (sigma) | -3.4 | +5.4 | +3.0 | +1.2 | -2.8 | -7.6 |

Completeness from the pilot's planted fakes (70% to 73%, flat across these bins) and false pairs from the shifted-sky control (1% or less) are in the fit ([data/results.json](data/results.json), [data/fit.png](data/fit.png)). The widest bin has 189 pairs where the model expects 325.

## 2. The model passes its own check
No perturbers: nothing is lost except by the tide (survival 1.0 up to 150,000 AU). Disc-like stellar density (0.1 Msun/pc^3, 10 Gyr): half the pairs survive at 0.16 pc, within a factor of 3 of the textbook 0.1 pc ([data/benchmark.json](data/benchmark.json)). Doubling the heavy-object mass beyond 1,000 Msun changes nothing, as expected when single close encounters dominate (rate set by the dark matter density, not the object mass).

## 3. Null test (frozen rule): fails
Stars plus tide, free amplitude and starting slope (best 1.85): fit statistic 125.9 for 4 degrees of freedom; bootstrap p = 0.00 (400 draws; the 95th percentile of the simulated statistic is 11). It fails in every nuisance scenario (6 and 12 Gyr, star density 0.005 to 0.05, total mass 0.8 and 1.6, completeness tilt of +-30%): statistic 88 to 132. A post-plan check with a disc-like 0.1 Msun/pc^3 also fails (95). The older group (speed at least 200 km/s, 359 pairs) fails weakly (p = 0.0025); the younger group (10,578 pairs) behaves like the whole sample. Pair speed was not tabulated against separation beyond these two counts.

## 4. What dark objects do to the fit (descriptive, not a limit)
With compact objects of 100 Msun or more as a share f of the dark matter, the fit is good (statistic 10 to 15) for f about 0.1 to 0.3; the 95% upper edge is 0.35 to 0.40 (fiducial), 0.15 to 0.55 across the scenarios, 0.7 to 0.8 if the local dark matter density were half. 10 and 30 Msun cannot fit (best f = 1 and still poor). Per the plan these are quoted only if the null model fits, and it does not, so they are **not limits**; [data/upper_f_vs_mass.png](data/upper_f_vs_mass.png) is a picture of the degeneracy.

## 5. Why no lead
The frozen rule needs all of: p under 0.01 (yes), a deficit in the outer bins and not the inner ones (no: the innermost bin is also low and bins 2 to 3 are high, a curved shape), robust to every scenario (yes), seen in both age groups (older group too small), and a dark-object fit that is better (yes). Not all hold. The decisive point is the post-plan check ([s05_exploratory.py](scripts/s05_exploratory.py), labelled exploratory): letting the STARTING separation distribution have one break (slope 1.7, steepening to 2.8 beyond 20,000 AU) with ordinary stars only gives a statistic of 3 with four free numbers. A real steepening at those separations (as seen at other times in wide-binary catalogues) is as good a reading as dark objects. The next test must separate them, for example by a population or age where stars and dark objects disrupt differently, or an independent measure of the starting distribution.

## Things to know
- Impulse approximation, equal-mass pairs, one fixed time-averaged star and dark matter environment, thermal eccentricities; not an N-body run. Strong-encounter sizes are followed explicitly, weak ones as a Gaussian.
- The age split by speed is weak (halo-like pairs are few). The ages are not measured.
- Completeness per coarse bin only (the pilot's fakes were not re-run with finer bins); same completeness in both age groups assumed.
- Compared with published limits (for example Ramirez and Buckley 2023, [arXiv 2209.08100](https://arxiv.org/abs/2209.08100)): not done here; their numbers were not checked.
- Data: pair list from TTS-0286; DR4 proper motions of the 44,776 pair stars from the ESA Gaia archive (it was briefly unavailable; retried, no other copy needed).
- Write-up by Claude (Sonnet 5.5).

## What is here
`scripts/disrupt.py` (model), `s01_pm.py` (proper motions), `s02_mc.py` (253-run grid), `s03_fit.py` (fit, bootstrap, limits), `s04_benchmark.py`, `s05_exploratory.py`, `s06_figs.py`; `data/` results, model integrals, figures.

## Suggested test improvements
- Fit the starting distribution with a free break and test it on pairs in a population where stars matter less (younger, disc-only, nearer than 300 pc) before reading anything as disruption.
- Re-run the planted fakes with finer separation bins so completeness is not assumed flat inside a coarse bin.
- Refit Gaia's per-visit positions for the widest pairs (the unmeasured part of the pilot).
- Match the control to brightness and distance, and add a no-disruption simulation of true pairs with El-Badry's published shape.

Hunch: none this run.
