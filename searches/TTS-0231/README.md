# TTS-0231: fresh blind set E (giant, small and multi-planet stars; lightly touched stars freed, sealed)

**Result:** a sealed set of 261 settled TOIs (192 confirmed planets, 69 confirmed false positives) built from stars the
project has not run its transit search on, ready to grade DIPLO's search-mode fix and Peel on stars set D never held.
DIPLO has not been run on it. Built 7 Dec 2026, the first set to use the "used vs lightly touched" rule
([TT PR 607](https://github.com/derek/transit-trials/pull/607)).

| What | Where |
| --- | --- |
| Rules, strata, groups, frozen inputs, seed rule, size and what the size can show | [prereg/PREREGISTRATION.md](prereg/PREREGISTRATION.md) |
| How to grade a release on it, ten grades per group and mode | [GRADING.md](GRADING.md) |
| Stars to run (blind ids FB5-001 to FB5-261, no labels) | [data/sample.csv](data/sample.csv) |
| Draw counts: eligible, drawn, left in the pool | [data/draw.json](data/draw.json) |
| Hashes of the rules, the sample and the sealed key | [prereg/HASHES.txt](prereg/HASHES.txt), `docs/blind_tests/SEALS.csv` |
| How the frozen inputs were built | [scripts/build_inputs.py](scripts/build_inputs.py) |
| The only code that opens the key | [scripts/score.py](scripts/score.py) |

The sealed answer key (`blind-test/FBS-E/sealed/answer_key.json`) and the frozen inputs (`blind-test/FBS-E/inputs/`)
are in the project folder, never in this repository: the inputs name every TOI star, and any star named here counts as used.

**What is in it.** Planets are confirmed twice (CP or KP in NASA's TOI list *and* in the NASA Exoplanet Archive's
confirmed-planet table at the same period); false positives are those the TESS follow-up team settled as false positives.
Stars come from three sources, always reported apart:

| Source | Planets | False positives | What it means |
| --- | --- | --- | --- |
| Never named | 0 | 43 | no place in the project named the star before |
| Lightly touched | 112 | 26 | named only because a list was matched against it or a different kind of study ran on it (eclipse or transit timing, a Kepler cross-check, a Gaia look-up); the transit search and the vetting tests never ran |
| Development half | 80 | 0 | planets of the November answer key's development half (as in sets C and D); 56 of them were also lightly touched |

By size: group `giant` has 161 planets and 60 false positives; group `small` has
13 small and 6 mid planets and 9 mid false positives; group `multi` has 12 planets. **The small and multi groups are too
small to show anything but a large change** (even 5 gained and none lost is p = 0.06); the giant group is the one with
power. 194 of the 261 stars are lightly touched in all (the flag is kept in the key, so a grade can compare them with
the 67 never-named stars).

**What it leaves out.** 168,390 used stars (the transit search or a vetting test ran on them, or they sit in a scorecard,
test, calibration file, case or earlier blind set, including all 281 of set D). 21,594 lightly touched stars were
allowed.

**What is left.** 125 development-half giant planets, kept in reserve (not drawn: the cap of 60 stopped a set of about
100 lightly touched giants from being mostly development half). No never-named confirmed planet exists any more; set F
needs newly settled TOIs (the monthly task counts them) or another source such as Kepler planets.

**What it cannot say.** Periods of 0.5 to 100 days only; giants dominate; **most planets were looked at by some other
method before**, which is why they are reported apart; and the stars follow what was left, not the real sky.
