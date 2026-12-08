# TTS-0239: Pulse second try, graded once on a fresh sealed set

**Result: four of the five pre-registered pass marks passed, but the false-alarm mark failed: 9 of 120 quiet stars were flagged (7.5%, 95% range 4.0-13.6%) against a bar of at most 5%, so by the rule written first the detector is still not trusted.** On the same 225 never-seen stars, binaries were found 73 of 80 times and the orbital period was right for 57 of 80 (strict) and 69 of 80 (lenient), both over their bars. Graded once on 7 Dec 2026 by [`scripts/grade.py`](scripts/grade.py) against [`prereg/PREREGISTRATION.md`](prereg/PREREGISTRATION.md), which was pushed (Transit Trials PR 630) before the run. First try: [TTS-0237](../TTS-0237/README.md).

| Pass mark (unchanged from the first try) | First try (TTS-0237) | Second try, fresh sealed set (95% range) | Verdict |
|---|---|---|---|
| B1: quiet stars flagged, at most 5% | 4 of 73 = 5.5% | 9 of 120 = 7.5% (4.0-13.6%) | **Failed** (bar: 6 stars) |
| B2: binaries found, at least 80% | 60 of 76 = 79% | 73 of 80 = 91% (83.0-95.7%) | Passed |
| B3 strict: right orbital period, at least 65% | 41 of 76 = 54% | 57 of 80 = 71% (60.5-80.0%) | Passed |
| B3 lenient: right period, half or double, at least 80% | 56 of 76 = 74% | 69 of 80 = 86% (77.0-92.1%) | Passed |
| B4: spotted stars called eclipse-like, at most 20% | 0 of 24 | 1 of 25 (0.7-19.5%) | Passed |

All 225 stars were measured (none "not measured"; the first try lost 12 to too little data).

## What the fresh set shows (no bars)
| Group | Stars | Found | Right period (strict) | Right period (lenient) |
|---|---|---|---|---|
| Detached binaries | 40 | 33 | 27 | 31 |
| Contact-like binaries | 40 | 40 | 30 | 38 |
| Spotted/rotating stars | 25 | 8 (1 called eclipse-like) | not graded | not graded |
| Quiet stars | 120 | 9 | | |

By true period: under 0.4 d, 15 of 15 found; 0.4-2 d, 22 of 23; over 2 d, 36 of 42. 71 of the 73 binaries found were found because a search beat its quiet-star level in its period band; 2 by the agreement rule (a smooth and a box peak at related periods).

## The nine flagged quiet stars
The set is spent, so this is a description, not a retune. Three look like real variables that Gaia's "not variable" flag did not catch: TIC 9380456 (a 2% signal, a fold that explains 92% of the variance, box strength 119 against a level of 21.8), TIC 380013112 (strength 93 against 20 in two searches) and TIC 38334883 (box strength 4,000). Three (TIC 250319160, 393548357, 308913401) have folds that explain under 10% of the variance and sit at 7-8 d or 0.19 d, where red noise lives; the other three are in between (folds explaining 30-55%). Whether any is a variable is not known and is not scored: they count as false alarms, as written. The same issue (a quiet control that is really variable) caught one star in each tuning set.

## What this means
The detector is much better than the first try (binaries found 79% to 91%, orbit right 54% to 71%) and than step 1 (false alarms 84% to 7.5%), but it did not clear the one mark on false alarms, and the pass rule said all four must hold. Nothing is relaxed and the set is not re-graded. Two honest ways forward, for Derek's call: ship it report-only in a star report with its measured false-alarm rate shown beside every result (7.5%, range 4.0-13.6%), or build a third try that adds a stricter fold test for weak, long-period signals and is graded on a new set.

## Suggested test improvements
- Check each quiet control against an independent variability source (Gaia epoch photometry, ZTF) before drawing it; three of nine "false alarms" may be real variables.
- Add a coherence test across sectors (the fold must repeat in each sector) to cut the red-noise cases at 7-8 days and 0.19 days.
- Draw the next set with 200 quiet stars: at 120 a 5% bar is 6 stars wide.

Files: `scripts/` (draw_group.py, run_set.py, evaltune.py, grade.py), `data/tuning/` (the 370 tuning stars' raw results), `data/sealed/` (inputs, key hash, raw results, grade.json, per_star.csv).
Detector: derek/diplo draft PR 189, commit [`0f1b64a`](https://github.com/derek/diplo/commit/0f1b64ab0928c22b81a1cd27614844c72f0c5031).
