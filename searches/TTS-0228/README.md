# TTS-0228: fresh blind set D (search mode by planet size, and multi-planet stars, sealed)

**Result:** a sealed set of 281 settled TOIs (179 confirmed planets, 102 confirmed false positives) that nothing in the
project had used, ready to grade DIPLO's search-mode fix (group `single`) and Peel (group `multi`). DIPLO has not been
run on it. Built 7 Dec 2026, after fresh blind set B ([TTS-0199](../TTS-0199/README.md)) was spent by the Cadence grade.

| What | Where |
| --- | --- |
| Rules, strata, groups, frozen inputs, seed rule, size and what the size can show | [prereg/PREREGISTRATION.md](prereg/PREREGISTRATION.md) |
| How to grade a release on it, once per group and mode | [GRADING.md](GRADING.md) |
| Folder rename from TTS-0227 (hashes unchanged) | [DEVIATIONS.md](DEVIATIONS.md) |
| Stars to run (blind ids FB4-001 to FB4-281, no labels) | [data/sample.csv](data/sample.csv) |
| Draw counts: eligible, drawn, left in the pool | [data/draw.json](data/draw.json) |
| Hashes of the rules, the sample and the sealed key | [prereg/HASHES.txt](prereg/HASHES.txt), `docs/blind_tests/SEALS.csv` |
| How the frozen inputs were built | [scripts/build_inputs.py](scripts/build_inputs.py) |
| The only code that opens the key | [scripts/score.py](scripts/score.py) |

The sealed answer key (`blind-test/FBS-D/sealed/answer_key.json`) and the frozen inputs (`blind-test/FBS-D/inputs/`)
are in the project folder, never in this repository: the inputs name every TOI star, and any star named here counts as used.

**What is in it.** Planets are confirmed twice: CP or KP in NASA's TOI list *and* in the NASA Exoplanet Archive's
confirmed-planet table at the same period (table fetched 7 Dec 2026). False positives are those the TESS follow-up
team (TFOPWG) settled as false positives. Stars are grouped by the TOI's listed planet size, with planets on stars that
have two or more listed signals in their own group:

| Group | Stratum | Planets (never used) | Planets (development half) | False positives |
| --- | --- | --- | --- | --- |
| single | small, under 4 Earth radii | 6 of 6 | 51 of 51 | 12 of 12 |
| single | mid, 4 to 8 | 1 of 1 | 23 of 23 | 24 of 33 |
| single | giant, 8 to 22.4 (DIPLO's giant-gate range) | 21 of 21 | 39 of 126 | 60 of 94 |
| single | oversize, 22.4 to 30 | none | 1 of 1 | 6 of 6 |
| multi | a planet on a star with 2+ listed signals (the weaker one preferred) | 12 of 12 | 25 of 25 | none eligible |

**What changed from sets B and C.** Groups by planet size, because the search-mode fix is about giant-sized signals
reaching the giant gates and small planets left *not settled*. A multi-planet group for Peel, where the weaker signal on
the star is preferred and the key lists the star's other signals. Any TESS light curve is allowed (two or more TESS-SPOC
full-frame sectors would have left 4 fresh giants instead of 21), with those stars reported on their own line. Each group
was to be graded once per mode, by the first release whose plan names it; since 7 Dec 2026 each group has ten grades
per mode with its per-star results sealed ([DEVIATIONS.md](DEVIATIONS.md)).

**Development half.** Only 40 never-used confirmed planets were left (21 giant, 12 multi, 6 small, 1 mid), too few to
test small planets. So 139 planets come from the development half of the November TOI answer key (TTS-0011), as for
set C: their TESS light curves were never used to choose a setting, only their Gaia catalogue values, to design the
Gaia gates. They are always reported apart from the never-used planets.

**What it leaves out.** 187,796 used stars: sets A, B and C's exclusion lists plus everything used since (the
verdicts table, both repositories, set B's Cadence grade, every project-file folder).

**What is left.** 87 development-half giant planets, 34 giant-sized and 9 mid-sized false positives, and no never-used
confirmed planet at all. A set E needs newly settled TOIs (the monthly task counts them), or another source such as
Kepler planets.

**What it cannot say.** Periods of 0.5 to 100 days only; one never-used mid-sized planet; most small and multi-planet
stars come from the development half; no false positive on a multi-planet star (Peel's false-alarm check stays the
scorecard's upside-down light curves); the groups follow the stars that were left, not the real sky.
