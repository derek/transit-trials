# How to grade a release on fresh blind set F (Kepler)

**Not gradable yet.** DIPLO cannot read Kepler light curves; this set exists so that the Kepler release
([Kepler and K2](https://github.com/derek/diplo/blob/main/docs/ideas/kepler-and-k2.md)) can be built on the open
development half and then graded once on stars nobody has learned from. The thread that writes the Kepler reader also
adds `scripts/score.py` (copy set E's, [TTS-0231](../TTS-0231/scripts/score.py); the key is read only by that script, and its pull request
must be tested on the development half, never on the sealed one).

**Reusable grading from the start** ([docs/BLIND_TESTS.md](../../docs/BLIND_TESTS.md#reusable-grading-from-7-dec-2026)):
ten grades per group and mode; per-star results go to `blind-test/FBS-F/sealed/per_star/` and nobody opens them while
the group is active; a plan with its pass marks is registered in `prereg/GRADING_PLANS.csv` before each run; a failed
grade is fixed on the development half, never by trying variants on the sealed stars.

## What to do first (the order matters)

1. Build the reader and tune **only** on `blind-test/FBS-F/dev/dev_half.csv` (155 stars with answers; open).
2. Register the plan: `plans/plan_<release>_<group>.md` containing `Groups graded: small|giant|multi`, the headline mode, the
   counts that must improve and those that must not get worse, and what is reported either way.
3. Run on every sealed star (`data/sample.csv`: Kepler id, period, epoch in Kepler days, duration, depth) and score.

## Groups

| Group | Stars | Notes |
|---|---|---|
| `small` | 108 planets (70 under 4 Earth radii, 38 from 4 to 8) and 100 false positives | the main group |
| `giant` | 18 planets and 100 false positives (60 from 8 to 22.4 Earth radii, 40 over 22.4, nearly all eclipsing pairs) | only the false-positive side has power |
| `multi` | 60 planets, the weaker signal of each star | whether weaker planets survive |

The answer key also carries the Kepler team's reason for each false positive (eclipse, centroid offset, not
transit-like): a grade may report "rejected, by reason". Wilson 95% ranges next to every fraction; a difference
smaller than the range is not an improvement.
