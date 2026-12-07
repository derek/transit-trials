# Grading plan: a shape test that cannot tell (DIPLO change "Silhouette") on fresh blind set C, given mode

Written 7 Dec 2026 08:02 UTC (12:02 AM Pacific), before any run of DIPLO on the set. The scorer's release key is
`silhouette` (the roadmap gives a version number only when a change ships).

Change graded: shape test that cannot tell (Silhouette)

Why this set grades this change and not the restless-star one it was drawn for: [DEVIATIONS.md](../DEVIATIONS.md),
7 Dec 2026.

**Item under test:** `calibration/deep_tests_v15.yaml` in derek/diplo
([PR 171](https://github.com/derek/diplo/pull/171), commit `9df2963abb6b2e6f2892b5a08939efe8bebc110d`, config `quick@10`; first registered naming `1375d69`,
which differs only in where one test file looks for the cutoff files): a shape test
(`shape.radius_ratio`) that ran, did not fail and did not reach its pass mark holds the signal back only while a
second star is possible, that is when `pixel.host` did not pass or any of `gaia.ruwe`, `gaia.ipd_multi_peak`,
`gaia.ipd_harmonic`, `gaia.companion` is flagged or missing. Otherwise it is information.
**Comparison line:** `quick@9` (`deep_tests_v14`) from the same commit: such a shape test always holds the signal
back. The two cutoff files differ only in that rule (the runner checks this and stops if not). Config and file
numbers may be renumbered when the branch is rebased; the comparison stays "with the rule vs without it".

**What was known when this was written.** Spent set B, given mode, with the shape test never holding back when not
measured (a looser rule than the one under test): planets kept 20 -> 34 of 78, false positives kept 2 -> 4 of 80.
The rule under test was fixed before any per-star shape number of set B was looked at; a set B re-run with full
shape numbers was still in progress and none of its results had been read. Nothing is known about set C: DIPLO has
never been run on it. This thread has seen the first two rows of `data/sample.csv` (ids, period, depth; no
labels) while writing the runner, and has not opened the key.

## What is run

- **Mode `given`, the only mode** (the change is in the deep tests, which the given-period path reaches for the
  most stars; the set's search-mode grade is not touched). The TOI period and duration from `data/sample.csv` go to
  `vet.measure` (`mode: given`); the quick gates run with `G0_stat`, `G0b_known`, `G0b_tce` and `G1_mirror` left
  out, a signal measuring 8 to 22.4 Earth radii judged by `giant_gates_v2` (as in sets A and B); a star that passes
  gets the deep tests (no TRICERATOPS).
- **Measured once, judged twice (declared now).** Each star's deep tests run once, under `deep_tests_v15`. The
  before line re-reads the same shape fit with `deep_tests_v14` (`fit.shape_check`) and keeps every other check as
  it is. So the lines share the light curve, the fits, the pixels and the Gaia look-ups; only the reading of a
  shape that cannot tell differs.
- **Calls:** `kept` (passes the quick gates and every deep test that can rule out; not the same as Vetted),
  `ruled_out` (first failed gate or test), `not_settled` (anything not measured, a crash, an outage, a timeout, a
  star with no TESS-SPOC full-frame light curve: DIPLO main reads only those until Cadence ships).
- Every star is run (all 108). Data: the run's own download folder; on an archive outage each file is tried on
  DIPLO's mirrors; if all fail the star is `not_settled` and the copy tried is named.
- Runs in Transit Trials GitHub Actions (`.github/workflows/blind-c-silhouette.yml`, runner
  `runs/silhouette/run_grade.py`), 8 shards, from `data/sample.csv` only (no strata, tags or labels).

## Pass marks

The change can only move a star from `not_settled` to `kept`.

1. **One-way check (a correctness mark).** No star is kept before and not kept after, and no star's `ruled_out`
   call changes either way. Any such move means the run or the code is wrong: the grade is reported as void and
   the change is not shipped on it.
2. **Headline, planets:** confirmed planets kept, all strata pooled (62 planets), go up by 6 or more (with no
   losses possible, 6 gained is an exact sign test p of 0.03). With fewer than 6 the notes say "no gain shown on
   this set".
3. **False positives:** confirmed false positives kept, all strata pooled (46), rise by at most 2, and newly kept
   planets are at least three times the newly kept false positives. Reported with Wilson 95% ranges before and
   after.
4. **Share:** after the change, the share of planets kept is higher than the share of false positives kept.
5. **No false positive reaches Strong candidate:** TRICERATOPS (repeated runs, mean and range, with the line
   "assumes the dip is real and a typical target") on every false positive newly kept, once the calls are in.
6. **Everything reported:** the restless strata and the 15 + 15 quiet controls apart; fresh (`restless`) and
   development-half (`restless_dev`) planets apart; the depth-under-1000-ppm cut; not-settled counts; and, from the
   raw file and without labels, how many stars had a shape test that could not tell, how many of those the rule
   still held back, and for which reason (pixel test, each Gaia flag, a missing Gaia value).

If mark 2 fails the change is reported as "no measurable gain on this set" and the coordinator decides whether it
ships. If mark 3, 4 or 5 fails the change is held and Derek decides. Nothing here edits a shipped or registered
file: a problem this grade shows is fixed on other stars, and this set cannot grade that fix. After this grade the
set's given-mode grade is spent.
