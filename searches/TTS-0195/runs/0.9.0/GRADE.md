# DIPLO 0.9.0 on fresh blind set A: lost 3 real planets on restless stars (graded once, 6 Dec 2026)

**Result:** the 0.9 candidate (periodic_gates_v11: the cleaning chosen at the dip's own time scale) **missed mark 1
of its plan and went the wrong way**: on restless stars it kept 9 of 25 real planets, against 12 of 25 for 0.8.0
(0 newly kept, 3 no longer kept, sign test p = 0.25). Marks 2 and 3 held: big-star planets 18 -> 20 of 32, long-transit
2 -> 2 of 8, ordinary 8 -> 9 of 15 (none lost); false positives kept 6 -> 7 of 60. All planets: 40 -> 40 of 80 (5 newly
kept, 5 no longer kept). By the plan, 0.9 does not ship as built without Derek's decision.

Plan: [plans/plan_0.9.0.md](../../plans/plan_0.9.0.md), registered before the run (Transit Trials PR 511). Calls:
`calls_0.8.0.csv`, `calls_0.9.0.csv` (cheap-gate calls, TOI period given, two vet records per star); runner
`run_fbsa.py`; scorer `scripts/score.py` (totals `blind-test/FBS-A/graded/0.9.0/totals.json` in the project folder).
Run 6 Dec 2026 06:10-06:12 UTC by Claude (`claude-opus-5-5`), diplo branch `claude/project-thread-c2bira` at c699b6a.

| Stratum | Planets kept, 0.8.0 -> 0.9 (of n) | False positives kept, 0.8.0 -> 0.9 (of n) | Planet flips (new / lost) |
| --- | --- | --- | --- |
| big_star | 18 -> 20 (32) | 4 -> 4 (20) | 4 / 2 |
| long_transit | 2 -> 2 (8) | 0 -> 0 (5) | 0 / 0 |
| restless | **12 -> 9 (25)** | 1 -> 1 (15) | **0 / 3** |
| ordinary | 8 -> 9 (15) | 1 -> 2 (20) | 1 / 0 |
| all | 40 -> 40 (80), 95% range 39-61% both | 6 -> 7 (60) | 5 / 5 |

Not settled: planets 12 -> 13, false positives 10 -> 8.

## Why (per-star file opened after this grade, as GRADING.md allows once the last planned release is graded)

The new rule switched 67 of the 140 stars to the notch cleaning (0.8.0: 10). That is far more than the restless third:
the rule compares the two cleanings' scatter in dip-length bins **with the real dips still in the light curve**. On a
star with a deep transit, the running median leaves the dips in (they count as scatter), while the notch cleaning
partly fits them away, so the notch cleaning "wins" on exactly the stars where it damages the signal. The three lost
restless planets show it plainly: signal-to-noise 328 -> 5.8 (failed G1_snr), 97 -> 11 (G1_seasons) and 179 -> 121
with one season going negative (G1_seasons). The design half could not show this: its fakes were sized 7-30 times the
noise, so none was deep enough to steer the choice.

This set is now spent for grading. No change is tuned to these stars; a fix is designed on other stars (planted fakes
that include deep dips) and needs a new sealed set to grade it.

The 0.8.0 calls re-made here match the 0.8 grade's saved calls except one first-failed gate (FB-105, both ruled out):
that grade judged giant-sized signals with giant_gates_v3, which was later dropped; 0.8.0 ships giant_gates_v2.
