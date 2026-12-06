# TTS-0199: fresh blind set B (confirmed planets and false positives, sealed)

**Result:** a sealed set of 158 TOIs (78 confirmed planets, 80 confirmed false positives) that nothing in the project had
used, ready to grade DIPLO 0.10, 0.11 and 0.13. DIPLO has not been run on it. Built 6 Dec 2026, after fresh blind set A
([TTS-0195](../TTS-0195/README.md)), which is spent once 0.9 is graded.

| What | Where |
| --- | --- |
| Rules, strata, frozen inputs, seed rule, size and what the size can show | [prereg/PREREGISTRATION.md](prereg/PREREGISTRATION.md) |
| How to grade a release on it, once per mode | [GRADING.md](GRADING.md) |
| Stars to run (blind ids FB2-001 to FB2-158, no labels) | [data/sample.csv](data/sample.csv) |
| Draw counts: eligible, drawn, left in the pool | [data/draw.json](data/draw.json) |
| Hashes of the rules, the sample and the sealed key | [prereg/HASHES.txt](prereg/HASHES.txt), `docs/blind_tests/SEALS.csv` |
| How the frozen inputs were built | [scripts/build_inputs.py](scripts/build_inputs.py) |
| The only code that opens the key | [scripts/score.py](scripts/score.py) |

The sealed answer key (`blind-test/FBS-B/sealed/answer_key.json`) and the frozen inputs (`blind-test/FBS-B/inputs/`)
are in the project folder, never in this repository: the inputs name every TOI star, and any star named here counts as used.

**What is in it.** Planets must be confirmed twice: CP or KP in NASA's TOI list *and* in the NASA Exoplanet Archive's
confirmed-planet table at the same period. False positives are those the TESS follow-up team (TFOPWG) settled as false
positives. Stars are grouped by the data they have, one group per release:

| Group | For | Planets | False positives |
| --- | --- | --- | --- |
| Only 2-minute or QLP light curves (under two TESS-SPOC full-frame sectors) | 0.13 | 15 of 17 eligible | 25 of 103 |
| A full-frame sector from 14 to 26 (2019-20 northern sky) | 0.11 | 21 of 26 | 20 of 71 |
| Full-frame sectors a year or more apart | 0.10 | 40 of 55 | 25 of 117 |
| Full-frame sectors within a year (control) | | 2 of 2 | 10 of 27 |

Every star also carries label-free tags in the sealed key, so a release can be graded on everything with, say, a gap of a
year, across groups.

**What changed from set A.** Planets are confirmed twice over, not only by the TOI list. Stars with only 2-minute or QLP
light curves are allowed, for 0.13. And each release is graded in two modes: on the TOI's given period (as set A), and
with DIPLO searching the star itself, search score included. Set A's given-period mode cannot see a change to the search,
which was the catch found while preparing 0.9.

**What it leaves out.** 165,982 stars: set A's whole exclusion list plus anything used since (the verdicts table, both
repositories including set A's sample, the hunt ledger and its star lists, and the blind-test, 0.8 and follow-up
folders of the project files).

**What is left.** About 22 eligible confirmed planets (2, 5, 15 and 0 in the four groups) and 238 false positives. That is
not enough for another set like this one: a set C needs newly settled TOIs, multi-planet stars (left out so far), or a
different source such as Kepler planets for DIPLO 0.14.

**What it cannot say.** No multi-planet stars, periods of 0.5 to 100 days only, and the groups follow the stars that were
left, not the real sky: only 2 planets have all their full-frame data within a year, so 0.10 has almost no control group
among planets (its control is the 10 false positives and the paired before and after).
