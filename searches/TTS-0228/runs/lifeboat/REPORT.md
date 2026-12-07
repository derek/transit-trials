# Lifeboat grade on blind set D (group `single`)

Grade 1 of 10 for group `single`, once per mode. Plan `plans/plan_lifeboat_single.md` (sha 598f1b96...). Totals only; no per-star file was opened.

**Result: every pre-declared mark is met in search mode (the headline) and in given mode.** DIPLO's own search keeps giant-sized planets it used to throw away, and no false positive got through.

Before: quick@9 (size bar applies to every signal). After: size routing to the giant gate list. Grade ran on diplo commit 2cb8a82 (then quick@10, no exact-math). The shipped config is quick@11: Lockstep's exact math plus the same routing code and the same gate values, so it was renumbered, not re-graded.

## Search mode (headline)
| | before | after | newly kept / lost |
|---|---|---|---|
| planets kept, all (142) | 11 | 22 (15.5%, range 10.5-22.3%) | 11 / 0, sign test p = 0.001 |
| giant + oversize planets (61 by measured size) | not split out | 11 (18%, range 10-30%) | no planet lost anywhere; small and mid planets: 0 newly kept |
| giant + oversize false positives (66) | 0 | 0 (range 0-5.5%) | +0 (limit +5) |
| all false positives (102) | 0 | 0 (range 0-3.6%) | 0 |
| fresh (never-used) planets (28) | 1 | 3 | 2 / 0, p = 0.5 (dev-half planets reported apart: 9 gained, p = 0.004) |

## Given-period mode
Planets kept 8 -> 19 of 142 (11 gained, 0 lost, p = 0.001); false positives kept 0 of 102.

## TRICERATOPS (label-blind, 13 stars newly kept in either mode, by blind id)
Tiers of the kept planets: search 2 strong candidate, 7 vetted, 13 not measured; given 2 / 9 / 8 (kept stars that were not newly kept are counted not measured, never a pass). No false positive was kept, so no false positive reached Strong candidate.

## Caveats
- Fresh (never-used) planets gained only 2 (search) and 1 (given) because set D has almost no fresh giants; most of the gain is on the dev half, reported apart.
- 45 planets are still "not settled" in search mode, 15 of them on `shape.radius_ratio` not measured (separate idea: `shape-test-not-measured`); G1_seasons is the first failure for 22 ruled-out planets.
- Per-star results stay sealed.
