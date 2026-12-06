# Design: a deep-tier false-positive line for the scorecard

**Status (6 Dec 2026, third partial result): 17 of the 22 known false alarms were caught by the deep tests (95% range 57-90%, Wilson), 0 got through, 5 were not measured.** Source: artifacts `deep-fp-star-*` of Actions runs 47594756725 (re-run with DIPLO 0.7.2 checkpoints), 47533756749, 47538888292 and 47525058534, scored with `tools/deep_fp_line.py score`; a newer run's result for a star replaces an older one. Earlier partial results: 11 of 22, then 16 of 22. The 5 not-measured stars (TIC 29374525, 160222069, 305026599, 345996087, 400595342) are missing the pixel test (`pixel.host`, and for four of them `shape.radius_ratio` too), not TRICERATOPS. They count as not measured, never as caught. Read this as "nothing got through in the 17 we could measure", not as a rate for all 22. Star 4 (TIC 29374525) was still running when this was scored; update this line if it finishes.
(thread "Find gaps in validation testing"). Adding a scorecard line is a testing-flow change
([AGENTS.md](../AGENTS.md)), so building it needs its own PR with the deep scorecard.

## The gap in plain words

The scorecard's small answer key ([TTS-0055](../searches/TTS-0055/README.md)) judges settled false positives with the
**cheap gates only**. On the development half there are 69 false positives: 38 are caught, 9 are unmeasured (the
measurement wandered to another signal, so they count as neither kept nor caught) and **22 pass every cheap gate**.
Those 22 are the ones that matter, because they are what the deep tests (dip-shape fit, pixel test, LEO-Vetter,
TRICERATOPS) exist to stop. Nothing in the scorecard says how many of the 22 the deep tests catch. A change to a deep
test could let more of them through and every number would stay the same.

(Correction: my first audit message said 31 survivors. That was 69 minus 38 caught; 9 of the 31 are unmeasured, not
survivors. The right number is 22.)

## What to build

A new line, `deep_small_fps_caught`, with denominator 22 (development half only; the locked half stays untouched):

1. Take the 22 stars below. For each, run the deep tests at the TOI period exactly as a real survivor would be
   (`pipeline.deep_periodic`, `deep_tests` file from the current config), **TRICERATOPS included**, because the
   run is judged on what the project would actually publish.
2. Caught = the final tier is Ruled out, or any deep test is outside its cutoff. Not caught = a tier of Weak
   candidate or better. **Unmeasured stays unmeasured** (an archive outage or a TRICERATOPS placeholder is never
   "caught" and never "passed"); the line prints three numbers: caught, passed, unmeasured.
3. Quote a Wilson 95% range next to it (22 trials is small: 20 of 22 is 71-97%).
4. Direction: higher is better. First value goes in via `--update-baseline`; later PRs may not lower it.

## Cost and where it runs

- Deep tests without TRICERATOPS: minutes per star. TRICERATOPS: about 70 minutes per star, only for stars that
  reach it. Worst case 22 x 70 min is about 26 hours of one machine; sharded over 4 machines about 6.5 hours.
  The existing sharded scorecard workflow can take it ([diplo speed roadmap](https://github.com/derek/diplo/blob/main/ROADMAP.md)).
- Runs in GitHub Actions, not on a thread machine (long jobs rule).
- Cheaper first step, if wanted: run without TRICERATOPS, then TRICERATOPS only on the ones still passing.

## Risks to name before building

- **Spent set.** These are settled TOIs with public dispositions; the dev half is already something the project looks
  at. Never tune a deep test to push this number up one star at a time. The locked half is the check.
- **Unstable TRICERATOPS.** The same star can give different scores run to run, so a star near its cutoff may flip.
  Record all runs; judge on the mean as the toolkit does.
- **Not measured must not hide failure.** If more than a few of the 22 come back unmeasured, the line is reported
  as incomplete, not as a pass.

## The 22 stars (development half, pass every cheap gate)

| TIC | TOI | Period (d) | NASA disposition | Cheap gates |
|---|---|---|---|---|
| 128501004 | TOI-1426.01 | 0.7900 | FP | pass |
| 13574905 | TOI-7905.01 | 2.1983 | FP | pass |
| 154459165 | TOI-611.01 | 3.1472 | FP | pass |
| 160222069 | TOI-854.01 | 5.8508 | FP | pass |
| 17416749 | TOI-2118.01 | 2.3448 | FP | pass |
| 18017227 | TOI-3890.01 | 0.6203 | FP | pass |
| 219151731 | TOI-2483.01 | 1.4853 | FP | pass |
| 230075120 | TOI-4110.01 | 0.7677 | FP | pass |
| 249067445 | TOI-957.01 | 0.8318 | FP | pass |
| 264303333 | TOI-2250.01 | 0.8153 | FP | pass |
| 269424395 | TOI-2042.01 | 2.4187 | FP | pass |
| 288471040 | TOI-4135.01 | 2.5140 | FP | pass |
| 29374525 | TOI-5440.01 | 3.8138 | FP | pass |
| 305026599 | TOI-7245.01 | 1.6878 | FP | pass |
| 322202434 | TOI-1617.01 | 1.4014 | FP | pass |
| 345996087 | TOI-1329.01 | 2.0220 | FP | pass |
| 358631536 | TOI-1343.01 | 3.4040 | FP | pass |
| 399642071 | TOI-4337.01 | 2.2888 | FP | pass |
| 400595342 | TOI-1034.01 | 3.6404 | FP | pass |
| 407394748 | TOI-1623.01 | 0.7523 | FP | pass |
| 5772442 | TOI-979.01 | 1.1058 | FP | pass |
| 75208638 | TOI-4257.01 | 4.6513 | FP | pass |

Source: `searches/TTS-0055/data/answer_key_small.jsonl.gz`, scored with `tools/scorecard.py` `small_answer_key` rules at this commit.
