# Grading plan: each weaker signal tested with the stronger ones taken out (DIPLO release "Peel") on fresh blind set D

Written 7 Dec 2026 (6 Dec, about 1 AM to 3 AM Pacific on the 7th), before any run of Peel on the set. The scorer's
release key is `peel` (the roadmap gives a version number only when a change ships).

Groups graded: multi

**Draft, not registered yet.** This file's hash goes into `prereg/GRADING_PLANS.csv` only once Peel is rebased on
the releases ahead of it and the DIPLO commit to grade is fixed; nothing is run on the set before that. Set D's
reusable-grading rules of 7 Dec 2026 ([GRADING.md](../GRADING.md)) apply: this grade uses one of the ten for group
`multi` in each mode, it is scored once per mode, and per-star results stay sealed.

**Item under test:** on a star with more than one signal, DIPLO's search takes each signal above the search cutoff
out and looks again (up to three passes), and every weaker signal is measured and tested with the stronger ones'
dips removed; real and upside-down light curves alike (derek/diplo docs/PEEL.md, draft pull request derek/diplo#177; the
`peel` block of a new periodic cutoff file, every gate line unchanged).
**Comparison line:** the newest shipped config without the `peel` block, from the same DIPLO commit. The two
configs differ only in the periodic cutoff file's `peel` block, so the pairing is strict: same code, same light
curves, same gates, same deep tests. Peel ships after other changes in the queue (2-minute and QLP light curves,
giant-sized signals judged by the giant list), so the branch is rebased on them first and the config numbers are
whatever is next then; the comparison stays "the config with the peel block vs the same config without it". The
commit and the two config names are recorded in the workflow run and in the report.

**When it runs.** Once, after the branch is rebased on the releases ahead of it. Not before: DIPLO's main branch
reads only TESS-SPOC full-frame light curves today, so many of this group's stars would come out `not_settled` on
both lines and the one grade would be wasted.

**Why this set can see it.** Group `multi` has 37 confirmed planets (12 never used, 25 from the development half),
each on a star with two or more listed signals, the weaker signal preferred, and the key lists each star's other
signals. It has no false positives, so false alarms are judged on other evidence (marks 4 and 5).

**What was known when this was written** (development only, on stars outside every blind set: 60 already-used
stars with two or more NASA-confirmed planets, 140 planets, quick tests only, both lines from one DIPLO commit;
derek/diplo docs/PEEL.md has the table): on 20 already-used stars with two or more confirmed planets (49 planets), same code with and without Peel: 35 of 49 planets listed by the search against 31, 20 against 18 passing the quick tests (41%, 95% range 28-55%, against 37%, 25-51%), 13 against 11 of the 29 weaker planets passing, no passing planet lost; the gain is inside the 95% range, so it is a hint, not a proven improvement.
The motivating star, TOI-270 (not in any set): its 11.38-day planet is ruled out on the flatness test before and
passes every quick test after; its 3.36-day planet is not listed before and passes every quick test after.
So the expected gain is small in count. With 37 planets this set shows a gain only if about six flip; a smaller
real gain will read "no gain shown on this set", which is not evidence of no gain.

## What is run

- **Headline mode `search`** (Peel acts in the search). On each star, each line runs its own search, real and
  upside-down, then vets and judges the peaks with its own config, as `diplo TIC...` does: `pipeline.triage_star`
  (real and upside-down), the star's own chance levels (`pipeline.null_cutoffs`), `pipeline.candidate_rows`.
  `G0_stat` is included (the signal must be above the star's chance level); only `G0b_known` and `G0b_tce` are left
  out (every star is a TOI). Every candidate within 1% of the TOI period that passes every quick gate gets the deep
  tests (the config's deep cutoff file, no TRICERATOPS; on the after line with the same stronger signals removed).
  **Call:** `kept` if such a candidate passes the deep tests; `kept` with first_failed_gate `period_x2` /
  `period_half` if only a candidate at twice / half the period does; `ruled_out` with the first failed gate or test
  of the best-matching candidate; `ruled_out` / `missed_period` if no candidate is near the TOI period;
  `not_settled` for anything unmeasured, a crash, an outage, a timeout, a star the release cannot read, or a TOI
  period outside the search's own range. "Kept" means "survives the quick gates and the deep tests without
  TRICERATOPS", not Vetted.
- **Secondary mode `given`** (reported, never used to rescue a missed mark): the TOI period and duration go to
  `vet.measure` (`mode: given`), with `G0_stat`, `G0b_known`, `G0b_tce` and `G1_mirror` left out, then the deep
  tests. On the after line the signals that line's own search took out are removed first, by the same rule as for a
  searched signal (`periodic.stronger_removed`: only signals taken out before the TOI's own, never the TOI's own).
- **Shortcut, declared now:** where a star's matched signal has the same measurement record (the same removed
  signals included) and passes the quick gates on both lines, the deep tests run once and serve both lines.
- `other_signals_kept`: for every star, the number of its other candidates (periods not within 1% of the sample's,
  nor twice or half of it) that pass every quick gate above the star's chance level. Counted at the quick-test
  level only, on both lines, as in the Lifeboat grade.
- Every star is run (all 281); the `single` group's calls are recorded and not scored here.
- Data: the run's own download folder, shared by both lines; on an archive outage each file is tried on DIPLO's
  mirrors; if all fail the star is `not_settled` and the copy tried is named.
- Runs in Transit Trials GitHub Actions (`.github/workflows/blind-d-peel.yml`, runner
  `runs/peel/run_grade.py`), 8 shards, from `data/sample.csv` only (no groups, strata, tags or labels).

## Pass marks

1. **Headline:** confirmed planets kept in group `multi`, `search` mode, go up, paired: more newly kept than lost,
   with an exact sign test p under 0.05 (six or more gained if none is lost). Never-used and development-half
   planets are reported apart, and so is `tag:weaker_signal`. Without p under 0.05 the release notes say "no gain
   shown on this set".
2. **Found:** the count of group planets with first failed gate `missed_period` (no candidate near the TOI period)
   does not rise, and is reported before and after.
3. **Other signals:** the group's `other_signals_kept` total does not fall, and is reported next to the key's count
   of other listed signals.
4. **No loss:** no planet kept before is `ruled_out` or `not_settled` after. One lost is reported and looked at
   after both modes are graded; two or more lost holds the release.
5. **False alarms** (the group has no false positives, so these come from the run's raw file, with no labels, and
   from the scorecard): (a) over all 281 stars, upside-down signals that pass every gate but the search score
   (`null_passers`) rise by at most 5 in total, and the number of stars whose chance level differs between the lines
   is reported; (b) over the stars outside group `multi` (one listed signal each; the total over all 281 minus the
   group's total from the scorer), `other_signals_kept` rises by at most 5: each such signal is an unlisted signal
   or a false alarm; (c) the Transit Trials deep scorecard's upside-down lines (`deep_null_false_alarms`,
   `pooled_null_false_alarms`) are not worse with the peel block, as every release needs.
6. **Time:** search seconds per star, before and after, reported (median, and the total).
7. **Everything reported:** every tag, both modes, not-settled counts, Wilson 95% ranges, flips both ways, first
   failed gates, the `ffi_2plus` line, never-used and development-half planets apart, light-curve source counts.

If mark 1 fails the change is reported as "no measurable gain on this set". If mark 2, 3, 4 or 5 fails the release
is held and the coordinator decides under the ship-if-net-better rule (Derek for mark 5), with a deeper look queued.
Nothing here edits a shipped or registered file: a problem this grade shows is fixed on other stars, and this set
cannot grade that fix.
