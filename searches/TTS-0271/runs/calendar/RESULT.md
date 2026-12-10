# Calendar on Kepler blind set F: grade 1 of 10 per group and mode (9 Dec 2026)

Graded the plans `plans/plan_calendar_{small,multi,giant}.md` (registered before the run; deviation note in
`../../DEVIATIONS.md`). DIPLO 5356831 (Calendar, diplo PR 245) merged with dd2da12 (Kepler reader, diplo PR 237),
`quick@16` before vs `quick@17` after, Kepler/K2 long-cadence light curves, TT Actions run 48335585757. Totals only,
from `score.py` (`blind-test/FBS-F/graded/calendar-*`); per-star lines stay sealed. A kept star here passed every quick
gate and every deep test that can run on Kepler; the TESS-image tests and TRICERATOPS are not measured, so no star
is above Weak candidate. Five of 24 shards hit the 350-minute limit: 9 of 386 stars have no result and count as not
settled on both lines.

| Group, search mode (headline) | Kept before | Kept after | Newly kept / lost | Sign test p | Mark |
| --- | --- | --- | --- | --- | --- |
| small: planets (108) | 10 (5-16%) | 33 (23-40%) | 23 / 0 | under 0.001 | 1 passed, 2 passed |
| small: false positives (100) | 1 (0-5%) | 2 (1-7%) | 1 / 0 | 1.0 | 3 passed (limit +5) |
| multi: planets (60) | 3 (2-14%) | 8 (7-24%) | 5 / 0 | 0.0625 | 1 **missed** (needs p under 0.05), 2 passed |
| giant: false positives (100) | 0 (0-4%) | 0 (0-4%) | 0 / 0 | 1.0 | 1 passed (limit +3) |
| giant: planets (18) | 1 (1-26%) | 3 (6-39%) | 2 / 0 | 0.5 | 2 passed |

Given mode (secondary): small planets 10 -> 33 (23 gained, 0 lost), small false positives 1 -> 2; multi planets 3 -> 7
(4 / 0, p 0.125); giant planets 1 -> 3, giant false positives 0 -> 1 (an eclipsing pair).
Multi, search mode: other listed signals kept 16 -> 70 of 99.

Not settled grew on the after line (small planets 15 -> 50) because more signals now reach the deep tests, where
`shape.radius_ratio` is not measured on Kepler (it leans on the TESS pixel test): the most common first stop for
planets after (35 of 108). Eight stars hit a search error (IndexError) on both lines. Both are Kepler-reader follow-ups,
not Calendar's.
