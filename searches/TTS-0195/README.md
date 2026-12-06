# TTS-0195: fresh blind set A (real planets and false positives, sealed)

**Result:** a sealed set of 140 settled TOIs (80 real planets, 60 false positives) that nothing in the project had used,
ready to grade DIPLO 0.8 and 0.9. DIPLO has not been run on it. Built 5 Dec 2026 (test bench item A of the DIPLO roadmap).

| What | Where |
| --- | --- |
| Rules, strata, seed rule, size and what the size can show | [prereg/PREREGISTRATION.md](prereg/PREREGISTRATION.md) |
| How to grade a release on it, once | [GRADING.md](GRADING.md) |
| Stars to run (blind ids FB-001 to FB-140, no labels) | [data/sample.csv](data/sample.csv) |
| Draw counts: eligible, drawn, left out | [data/draw.json](data/draw.json) |
| Hashes of the rules, the sample and the sealed key | [prereg/HASHES.txt](prereg/HASHES.txt), `docs/blind_tests/SEALS.csv` |
| The only code that opens the key | [scripts/score.py](scripts/score.py) |

The sealed answer key is in the project folder (`blind-test/FBS-A/sealed/answer_key.json`), never in this repository.

**What is in it.** 80 planets: 32 on big or old stars (radius 1.5 Sun or more, or log g under 4.1), 8 with transits of 5 hours or
more on ordinary stars, 25 on restless stars, 15 on ordinary stars (the control). 60 false positives: 20, 5, 15 and 20 in the
same four groups. "Restless" is the third of the remaining stars whose light wanders most on the 6-hour scale
(`scripts/wander.py`; cutoff 925.8 ppm).

**What it leaves out.** 165,832 stars: everything in the verdicts table except the TOI answer-key study, every star named in
either repository (this includes the subgiant hunt samples TTS-0092 and TTS-0096 to TTS-0113 used for DIPLO 0.8), the 40
stars of TTS-0057, the fresh scorecard sets, and every star named in the hunt ledger and the earlier blind-test folders.

**What it cannot say.** The 80 planets are the settled TOIs that remained after those exclusions: 169 planets and 275 false
positives were eligible, so the draw takes about half of the planets and one in five of the false positives. Planets near
the 0.5 to 100 day range with a full-frame light curve only; no multi-planet stars; no planets under 2 sectors of data.
Stratum quotas were chosen to give the two releases enough stars to measure a change, not to mirror real sky.
