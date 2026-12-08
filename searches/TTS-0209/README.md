# TTS-0209: fresh blind set C (restless stars, sealed, for DIPLO 0.9)

**Result:** a sealed set of 108 TOIs for grading the redesigned DIPLO 0.9 (small dips on restless stars): 47 confirmed
planets on restless stars (7 never used anywhere, 40 from the development half of the November TOI answer key), 31
confirmed false positives on restless stars, and a quiet-star control of 15 planets and 15 false positives. DIPLO has
not been run on it. Built 6 Dec 2026, after 0.9's first version failed on fresh blind set A
([TTS-0195](../TTS-0195/README.md)), which is now spent.

The rules were pushed under the folder name TTS-0207 (commit 04a8572) before the draw; another search took that
number on main at the same time, so the folder was renamed TTS-0209 after the draw. No file content changed: the
pre-registration's hash (and so the seed) is the same.

| What | Where |
| --- | --- |
| Rules, strata, frozen inputs, seed rule, size and what the size can show | [prereg/PREREGISTRATION.md](prereg/PREREGISTRATION.md) |
| How to grade 0.9 on it, once per mode | [GRADING.md](GRADING.md) |
| Grades the restless-star change whatever its release number (dust fix took 0.9.0) | [DEVIATIONS.md](DEVIATIONS.md) |
| Stars to run (blind ids FB3-001 to FB3-108, no labels) | [data/sample.csv](data/sample.csv) |
| Draw counts: eligible, drawn, left in the pool | [data/draw.json](data/draw.json) |
| Hashes of the rules, the sample and the sealed key | [prereg/HASHES.txt](prereg/HASHES.txt), `docs/blind_tests/SEALS.csv` |
| How the frozen inputs were built; how restlessness was measured | [scripts/build_inputs.py](scripts/build_inputs.py), [scripts/wander.py](scripts/wander.py) |
| The only code that opens the key | [scripts/score.py](scripts/score.py) |

The sealed answer key (`blind-test/FBS-C/sealed/answer_key.json`) and the frozen inputs (`blind-test/FBS-C/inputs/`)
are in the project folder, never in this repository: the inputs name every TOI star, and any star named here counts as used.

**Restless** means the star's light wanders slowly by 925.8 parts per million or more over 6-hour stretches (set A's
cutoff, kept as a number so the word means the same thing). **Planets** are confirmed twice: CP or KP in NASA's TOI
list and in the NASA Exoplanet Archive at the same period. **False positives** are the TESS follow-up team's (TFOPWG).

**Why it is not all fresh stars.** After sets A and B, only 45 never-used confirmed planets were left, and only 7 of
them are on restless stars: too few to show any change. Derek chose (6 Dec 2026) to add the 40 restless planets of the
answer key's development half as their own group. Those stars were used once, in November 2026, to design the Gaia
catalogue checks; their light curves were never used to choose anything. The two groups are always reported apart.
Stars with more than one TOI are also allowed this time (one TOI per star, chosen by the seed).

**What it leaves out.** 187,309 used stars: sets A's and B's exclusion lists, both repositories (sets A and B, the
scorecards, known answers, Trackway, the 0.8 and 0.9 benches), the verdicts table, and every project-file folder
(set B scanned 16; this set scans all 80, including the 0.9 thread's own restless bench).

**What is left.** No restless confirmed planet and no restless false positive is left, fresh or from the development
half. 23 quiet fresh planets, 115 quiet false positives and 207 quiet development-half planets remain.

**What it can show.** On 47 restless planets, 6 newly kept with none lost is p about 0.03 (exact sign test). With 31
restless false positives, none let through means under 10%. The 7 fresh restless planets alone cannot show a change
and are never a headline.

## Silhouette grade (given mode, set C, grade 1 of 10; scored 8 Dec 2026)

**Result: it passed every mark.** With the shape rule "a shape test that cannot tell holds a signal back only while a
second star is possible" (Silhouette, DIPLO PR 171), 27 of the 62 planets are kept, up from 6, and none of the 46 false
positives is kept, as before. Nothing that was kept before was lost (21 newly kept, 0 no longer kept; exact sign test
p under 0.0001). The score reads totals only; per-star results are sealed in `sealed/per_star/` and were not opened.

| Mark (plan_silhouette_given.md) | Needed | Result |
| --- | --- | --- |
| One-way check (nothing kept is lost, no ruled-out signal changes) | holds | holds: 21 moved from "not settled" to kept, 0 the other way |
| Planets kept | +6 or more of 62 | 6 -> 27 (+21); 95% range of the kept share 32 to 56% (before 5 to 20%) |
| False positives kept | +2 at most of 46 | 0 -> 0 (95% range 0 to 8%) |
| Planets gained at least 3 times the false positives gained | yes | 21 against 0 |
| Planet share kept above false-positive share kept | yes | 44% against 0% |
| No false positive reaches Strong candidate (TRICERATOPS on every newly kept star, label-blind) | none | none: the 21 newly kept stars came out 20 Vetted, 1 Strong candidate, and the Strong candidate sits in the planet group |
| Quiet stars, 15 planets + 15 false positives | reported apart | planets 2 -> 6 of 15, false positives 0 -> 0 of 15 |
| Restless stars, apart | reported apart | fresh 7 planets: 0 -> 2 (too few to show a change, never a headline); development half 40 planets: 4 -> 19 |
| Depth under 1000 ppm | reported | planets 0 -> 1 of 5; false positives 0 of 1 |

Every ranked set of stars where something moved went the same way. Cannot-tell counts, from the label-free run: of 60
signals that reached the deep tests, 42 had a shape test that could not tell, and 16 stayed held back because a second
star was still possible (pixel test not measured 9, not passed 6, Gaia noise flag 2, Gaia multi-peak 1; one star counted
twice).

**What to keep in mind.**
- The grade ran on DIPLO commit 9df2963, where this rule was `deep_tests_v15` in `quick@10`. It shipped as
  `deep_tests_v16` in `quick@15` (after Lockstep, Lifeboat, Mosaic, Spotlight and Cadence), so the pixel test (Spotlight)
  and the light-curve sources (Mosaic, Cadence) differ from what was graded. The deep scorecard on the shipped code
  found nothing worse. The set C numbers describe the rule, not exactly the shipped configuration.
- The 6 planets that were kept before the change carry no TRICERATOPS tier, so they count as "not measured" in the tier
  counts. The 21 newly kept stars all have a tier: 18 from the first run, 3 (FB3-010, FB3-041, FB3-085) from a second run
  that split each star's 20 repeats over 4 machines (the first run's machine for these three hit the 350-minute limit or
  was lost). Same calculation, same inputs.
- This is one grade of ten for set C in given mode. Search mode was not graded here.
