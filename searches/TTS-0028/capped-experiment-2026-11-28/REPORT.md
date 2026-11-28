# Circumbinary search: two attempted upgrades that did not help

*Run 2026-11-27/28 by Claude (model claude-fable-5-2) for Derek. Numbers are recomputed from the files in `data/` by `../scripts/summarize.py` (run with `CBP_STAT=snr_cap`); see [numbers.md](numbers.md).*

## In plain words

The [corrected-clock search](../REPORT.md) recovers the known planet TOI-1338 b but finds only 23 of 265 planted fake planets. Its largest loss looked fixable: on 114 stars a single strong event (a leaked eclipse, a glitch, a flare) filled the list of signals and hid the planted planet. We tried two fixes. **Neither improved the search, so the search in the toolkit is unchanged.** The code for both is kept here as a patch file, with its tests, so nobody has to write them again to check.

## What was tried

1. **Mask and repeat.** When the strongest signal is one lone event, cut it out and search again (up to two more times). On 12 planted planets that had been hidden this way, it uncovered 2, at twice the run time. The reason: these stars do not have one lone event, they have many.
2. **Capped score.** In the search, no single 30-minute point may count for more than 4 times the noise. A huge lone event then weighs no more than a modest one. On the same 12 stars it uncovered 4, at no extra run time (3 with a cap of 3 or of 6). This looked better, so it went to the full test: upside-down, real and planted passes of all 282 binaries.

## Result of the full test (capped score)

| | Search as merged | Capped score |
|---|---|---|
| Cutoff, 3-4 passages | 51.7 | 25.53 |
| Cutoff, 5 or more passages | 19.38 | 27.93 |
| TOI-1338 b | 30.3 (well clear) | 28.5 (just clear) |
| Planted planets recovered | 23 of 265 (9%) | **11 of 265 (4%)** |
| Dips of 0.2% or deeper, 5+ crossings | 18 of 62 | 10 of 62 |
| Stars above the cutoff that are not known hosts | 2 (one a weak lead) | 0 |

What went wrong: with single big events muted, the search picks up *groups* of several strong events instead. In the upside-down data those groups are flares, they pass the per-signal checks, and their ordinary scores were enormous (up to 68.8). We then capped the final score the same way as the search score (this was decided after seeing the upside-down pass, and is the score used in the table), which brought the bar down to 27.93 for signals with five or more passages. That is still well above the 19.38 of the merged search, set by one flare star (TIC 238196979). Most planted planets have five or more passages, so the higher bar cost more than the capped search gained: the search itself picked out about as many planted planets as before (it failed to pick out 184, against 187), but 51 of those it did pick out fell under the bar (30 before).

Two things were better with the cap, and are worth remembering: the cutoff for signals with only 3-4 passages halved, and the real pass was cleaner (the weak lead TIC 350141132 from the first run does not clear the bar here, which supports reading it as leftovers and not a planet).

Known planets in Kepler data, capped score: Kepler-16 b, 34 b, 38 b and 64 b are found by period (34 b is new), but 16 b's score drops from 92.8 to 12.4 because its dips are deep and the cap removes most of their weight.

## What this means

- The merged search (`circumbinary_gates_v1`, no cap, no masking) is unchanged. No cutoff file was added.
- The real pass of this experiment found nothing new: only TOI-1338 b and the known NASA candidate TOI-1229.01 are above its cutoffs.
- The loss to lone events is real but is not the bottleneck it looked like. The bottleneck is that strong events on these stars come in numbers, in both directions (dips from leaked eclipses and spots, brightenings from flares). A next attempt should remove those events for what they are (model and subtract flares before the upside-down run; refit eclipse times per cycle so eclipses do not leak) instead of down-weighting them.

## Files

- The tried code: [capped_search.patch](capped_search.patch). It adds `search(clip=..., mask_rounds=...)` and the capped score `snr_cap` to `tools/transit/circumbinary.py`, their tests (with a canary), and a `CBP_CLIP` setting to the run scripts. It is not applied in the repository: the toolkit is exactly as merged. Apply it with `git apply` to reproduce this run.
- Per-star results of the three capped passes: `data/*_vetted.jsonl.gz`; known planets: `data/known_answers.json`; numbers: [numbers.md](numbers.md). In these files `snr` is the ordinary score and `snr_cap` the capped one; `numbers.md` uses the capped one.
- To regenerate: apply the patch, then in `../scripts`, with `CBP_CLIP=4` and `CBP_OUT=<this folder>/data` set: `python3 run_sample.py inverted|real|injected`, `python3 run_sample.py revet <pass>`, `python3 known_answers.py`, then `CBP_STAT=snr_cap python3 summarize.py`. About 3.5 hours per pass on 4 cores.
- No verdict rows were changed: the rows from the merged search stand. The real pass of this experiment is recorded as information rows (test `cbp.corrected_clock`, sample `circumbinary-cvz-ebs-capped-experiment`; `scripts/record_info.py`).
