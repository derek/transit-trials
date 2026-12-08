# Peel on fresh blind set D, group `multi`: grade 1 of 10 in each mode (8 Dec 2026)

**Result: no gain shown on this set.** In `search` mode (the headline) the planets kept stay at 8 of 37 (95% range 11-37%) before and after:
0 newly kept, 0 lost, sign test p = 1.0. Marks 2 to 5 pass. Plan: `plans/plan_peel_multi.md` (sha 4c3156cc, registered 8 Dec).
Run: TT Actions run 48115943812, DIPLO draft PR 177 at df97fc63; before = `quick@15`, after = `quick@16` (differ only by the `peel` block).
Scored once per mode (grade 1 of 10 each); per-star results stay sealed. Totals: `/mnt/project-files/blind-test/FBS-D/graded/peel-multi-{search,given}/totals.json`.
Calls and raw output: `/mnt/project-files/blind-test/FBS-D/runs/peel/`.

| Mark | Search mode (headline) | Verdict |
|---|---|---|
| 1 Planets kept goes up (paired, p < 0.05) | 8 -> 8 of 37; 0 gained, 0 lost, p = 1.0. Never-used 4 -> 4 of 12, development half 4 -> 4 of 25 | **not met: no gain shown** |
| 2 `missed_period` does not rise | 19 -> 9 of 37 (the search now lists a signal near the TOI period on 10 more stars) | met |
| 3 `other_signals_kept` does not fall | 20 -> 22 of 54 other listed signals | met |
| 4 No planet lost | 0 lost | met |
| 5 False alarms (a) upside-down passers over 281 stars | 14 -> 14; chance level differs on 1 star | met |
| 5 (b) other signals kept outside the group | 1 -> 1 | met |
| 5 (c) deep scorecard upside-down lines | 0 -> 1 `deep_null_false_alarms` (Derek accepted, TT PR 677) | accepted trade-off |
| 6 Time | search median 5.8 s -> 11.4 s per star (2.0x); total 0.60 h -> 1.23 h | reported |

Where the extra found signals went: the planets that were `missed_period` are now mostly `ruled_out` on a later test (first failed gates now include
`G1_single` 3, `G1_seasons` 3, `G0_stat` 4, shape and pixel tests unmeasured 4+1) or `not_settled` (3 -> 5 of 37). So Peel finds the signal but the later tests
still stop it on this set; this grade cannot tell which test, and per-star results stay sealed.

**Given mode (secondary, reported only):** kept 11 -> 12 of 37 (1 newly kept, 0 lost, p = 1.0), `not_settled` 3 -> 7 (more stars unmeasured on the
shape and pixel tests after the stronger signals' dips are removed).

Whole set (all 281 stars, own calls files): search kept 52 -> 52, not settled 62 -> 69; given kept 56 -> 57, not settled 65 -> 69.

**Reading it.** With 37 planets only about six flips could show a gain, so a small real gain would read this way (the plan said so). The release notes say
"no gain shown on this set". No TRICERATOPS step: the group has no false positives and the plan has no tier mark.
