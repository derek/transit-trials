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
