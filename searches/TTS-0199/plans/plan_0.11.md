# Grading plan: the exposure-time fix (released as DIPLO 0.10.0 "Shutter"; this set calls it 0.11) on fresh blind set B

Written 6 Dec 2026, before any run on the set. The set's own documents call this item "0.11" (the roadmap has since
renumbered it; it shipped as DIPLO 0.10.0, diplo #66). The scorer's release key stays `0.11`.

**Item under test:** sectors 14-26 full-frame data are integrated over their real 30-minute exposures instead of 10
minutes, in the transit fit and in the exposure time given to TRICERATOPS (`deep_tests_v13`, configs `quick@8` /
`full@8`). **Comparison line:** the same release with `quick@7` (`deep_tests_v12`, old times). Both configs ship in
DIPLO 0.10.0 and differ only in this table, so the pairing is as strict as it can be: same code, same data cache, same
cheap gates, only the exposure times differ. (`quick@7` gives 0.9.0's results; diplo's tests pin that.)

**Why this set can see it.** The 2019-20 northern-sky stars are the `north_y2` stratum (21 confirmed planets, 20
confirmed false positives); the tag `any_ffi_14_26` also catches stars in other strata. Stars with no sector 14-26 data
must give exactly the same call before and after: the change touches nothing for them.

## Named question (the Opus review's worry, asked before the run)

Do longer modelled exposures soften the dip's edges enough that V-shaped false alarms (eclipsing pairs) stop failing
the shape test and the star-density test, so that more false positives get through? Answered from: false positives kept,
before and after, on `any_ffi_14_26` stars; and how many false positives the shape and density tests fail before and
after (reported in the deep-test outcome columns). A fair answer needs the count, not only the verdict.

## What is run

- Mode `given`: the TOI period, epoch and duration from `data/sample.csv` go to `vet.measure` (`mode: given`); the
  search score gate `G0_stat`, `G0b_known`, `G0b_tce` and the mirror test `G1_mirror` are left out (in `given` mode
  there is no search mode to measure the mirror strength in, so that gate always says not measured; found in a smoke test on
  Ember, a star outside the set, before any run on the set; same for both lines). The exposure change does not touch the search, so
  `search` mode is not run (GRADING.md allows this when a change cannot move it; say so in the report).
- Cheap gates first (`periodic_gates_v10`, giant-sized signals by the giant gates, as sets A and TTS-0057). A star
  that fails a cheap gate is `ruled_out` for both lines (identical by construction) and gets no deep run.
- Every other star gets the deep tests (`pipeline.deep_periodic`, `run_triceratops=False`) twice, with `deep_tests_v12`
  and with `deep_tests_v13`. Call: `overall()` verdict `pass` is `kept`, `fail` is `ruled_out`, anything unmeasured, a
  crash or an outage is `not_settled` (never a pass, never dropped).
- TRICERATOPS is **not** run for the whole set (158 stars x 2 does not fit). It is run afterwards, with repeated runs
  (mean and range), on the stars that are `kept` under either line AND have any sector 14-26 data, and reported
  separately. No false positive may reach Strong candidate (FPP under 1.5%, NFPP as the rules say), checked there.
  "Kept" here means "survives the cheap gates and the deep tests without TRICERATOPS", not Vetted.
- `holdout` column: the hold-out outcome from the deep run (`pass`, `fail`, `not_measured`, `not_run`); `lc_source`:
  `tess-spoc`. The shape and density test outcomes per star are saved in the run's raw file for the report, not in the
  calls file.
- Data: local saved data first (6 Dec 2026), then the archives; another copy of the same data on an outage, said so.

## Pass marks

1. **Must hold or improve:** planets kept on `tag:any_ffi_14_26` goes up or stays the same (paired, exact sign test
   reported either way). The change is a more correct model of the data, so no loss is expected; each planet lost is
   named in the report by count only (totals only until the last planned release is graded).
2. **Must not move:** stars without any sector 14-26 data that have full-frame data (`tag:no_ffi_14_26_with_ffi`): zero
   flips in either class. A flip there means the change leaked, and stops the release's grade as "not clean".
3. **False positives:** false positives kept on `any_ffi_14_26` stars rise by at most 2 (about the 95% range on the
   40-odd false positives of that tag), over the whole set at most 3. This is the V-shape question's headline.
4. **No false positive reaches Strong candidate** in the TRICERATOPS follow-up.
5. Everything is reported: all four strata and the tags, both classes, not-settled counts, Wilson 95% ranges, flips both
   ways, shape and density outcome counts before and after.

If mark 1 or 2 fails, the release is reported "not as intended" and a fix is queued as an idea file (a fix is checked on
other stars; this set cannot grade it). If mark 3 or 4 fails, the shipped exposure table is flagged to Derek as a
possible trade-off. Nothing here edits a shipped file: the set is spent after this grade.
