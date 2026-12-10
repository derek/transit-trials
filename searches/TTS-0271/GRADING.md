# How to grade a release on fresh blind set F (Kepler)

**Gradable since 9 Dec 2026.** DIPLO reads Kepler and K2 light curves with `--kepler` (the reader, "Lookback",
[derek/diplo PR 237](https://github.com/derek/diplo/pull/237)). The scorer is [`scripts/score.py`](scripts/score.py)
(copied from set E's; the key is read only there; tested on made-up keys, `tests/test_blind_set_f.py`). On Kepler the
tests that read TESS images (pixel host and centroid, apertures) and TRICERATOPS are not measured for every star, so a
plan must say what `kept` means (the first plan, [plans/plan_calendar_small.md](plans/plan_calendar_small.md), leaves
the image tests out of the call on both lines and records them; a kept Kepler star is at most Weak candidate).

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
