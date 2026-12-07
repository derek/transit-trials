# TIC 178534327: the 5.58-day dip from NASA leftovers batch 3, judged again on DIPLO 0.13.0 (ruled out)

**In plain words:** the dip does not hold up. Back in [TTS-0149](../TTS-0149/README.md) this star's 5.58-day dip passed
every cheap vetting test except one, the "is the light flat between dips" test, and the old analysis left it
undecided. The toolkit has been updated since then (the flatness test was loosened in 0.8.0, and again with later
cutoff files). On the newest cutoffs shipped with the pinned toolkit (DIPLO 0.13.0, `periodic_gates_v11`) it still
fails that test, so it is ruled out for now, not a lead. No new candidate.

Run 7 December 2026 by Claude (model `claude-sonnet-5-5`), as an hourly follow-up (queue file Q-0022).

## What was done

- Took the saved search peaks for the star from TTS-0149 (`../TTS-0149/data/search.jsonl.gz`, one star, 11 peaks above
  the floor) and ran the cheap vetting tests again with `pipeline.triage_star` and `periodic_gates_v11` (frozen file,
  DIPLO 0.13.0). Script: `scripts/rerun.py`; full output: `data/triage_v11.json`. No search was redone, no cutoff
  or gate changed, and the data came from the shared cache (no outside server was needed).
- The main signal (P = 5.5849 d, depth about 2,030 ppm, 11 dips, about 3.5 Earth radii, signal-to-noise 25) passes
  every other cheap test (odd/even, secondary eclipse, seasons, size, duration, spin match) and fails only the
  flatness test: out-of-transit chi-square 6.90 against a limit of 3. The red-noise version (4.62 against 3) does not
  rescue it, so the "leftovers under 10% of the dip" rule never applies.
- Because it fails a cheap test, the deep tests (pixel, LEO-Vetter) were not run, following the cheapest-first rule.
  TRICERATOPS was never in scope for an hourly run: **unmeasured**, not needed since the signal is ruled out.
- Verdict row: `vet.oot_chi2` fail for this signal (run `2026-12-07_Q-0022-TIC178534327_1d3e0c`). The old TTS-0149
  row ("unmeasured, held for re-check") stays as the record of the old method.

The other ten peaks are the same dips at other periods (halves, doubles, neighbours of 5.585 d) and fail for the
same reason or because they fall below the cutoff from TTS-0149's upside-down run.

## Caveat

TTS-0149's upside-down run (the cutoff baseline) was on the 0.4.0 toolkit with `periodic_gates_v8`; this check
reused its search peaks and judged them with the newer gates, but did not recompute the null cutoff on 0.13.0
(the unchanged search is the same code, only the judging changed). Flatness is not a null-cutoff test, so the
verdict does not depend on it. Not measured: whether a stellar-variability pattern at about 5.3 d (the star's
spin, found at 5.27 d) is what makes the baseline uneven.

## Hunch

Hunch: none this run.

## Suggested test improvements

None.
