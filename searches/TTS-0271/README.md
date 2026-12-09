# TTS-0271: fresh blind set F (Kepler planets and Kepler false positives, sealed, development half open)

**Result:** a sealed set of 386 Kepler objects of interest (186 confirmed planets, 200 confirmed false positives) and an
open development half of 155 more, drawn on 9 Dec 2026 from a pool of 1,632 planet stars and 3,625 false-positive stars (a pool that is
thousands of stars deep). It is the new supply for blind tests after the TESS list ran dry. DIPLO cannot read Kepler
light curves yet and has not been run on any of it.

| What | Where |
| --- | --- |
| Rules, quotas, frozen inputs, seed rule (written and pushed before the draw; revised once before it, see the top of the rules) | [prereg/PREREGISTRATION.md](prereg/PREREGISTRATION.md) |
| How to grade a release on it, ten grades per group and mode | [GRADING.md](GRADING.md) |
| Stars to run (blind ids FB6-001 to FB6-386, no labels) | [data/sample.csv](data/sample.csv) |
| Draw counts: pool, drawn, reserve | [data/draw.json](data/draw.json) |
| Hashes of the rules, the sample and the sealed key | [prereg/HASHES.txt](prereg/HASHES.txt), `docs/blind_tests/SEALS.csv` |
| How the exclusion list and the draw were made | [scripts/build_inputs.py](scripts/build_inputs.py), [scripts/draw.py](scripts/draw.py) |

The sealed key (`blind-test/FBS-F/sealed/answer_key.json`), the open development half (`blind-test/FBS-F/dev/dev_half.csv`)
and the frozen inputs are in the project folder, never in this repository.

**In plain words.** Kepler (2009 to 2013) watched one patch of sky for four years; its team settled thousands of dips as
planets or as false alarms such as two stars eclipsing each other. Those answers are public and were decided by others, and
none of our tests were designed on them, so they are a fair exam for a tool that learns to read Kepler. Before anyone
writes that Kepler reader, this draw splits the stars: **the development half is for building and tuning; the sealed
half is the exam**, graded ten times at most per group, with only totals ever shown. about 1,400 planets and 3,300 false
positives stay undrawn as the reserve for later sets.

| Group | Planets | False positives | What it can show |
| --- | --- | --- | --- |
| `small` (under 8 Earth radii) | 108 | 100 | a change of about 10 points |
| `giant` (8 and up) | 18 | 100 | false-positive rejection well; planets only a large change |
| `multi` (planet on a star with 2 or more Kepler signals) | 60 | none | whether weaker planets are kept |

**Limits, said plainly.** Only 23 giant planets were left after exclusions, so the giant group cannot show a planet gain
(its false positives are plentiful). A Kepler-field star that a TESS hunt searched, with no TIC id in NASA's table
(mostly false positives), is not excluded; nothing was tuned on such a star, but it is reported here and not hidden.
The sealed answers are the Kepler team's own, public in the literature, so what the seal protects is that the project
never builds or tunes on them.
