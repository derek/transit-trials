# Grading plan: giant-sized signals judged by the giant-planet tests (DIPLO release "Lifeboat") on fresh blind set D

Written 7 Dec 2026 06:58 UTC (6 Dec, 10:58 PM Pacific), before any run of DIPLO on the set. The scorer's release key is
`lifeboat` (the roadmap gives a version number only when a change ships).

Groups graded: single

**Item under test:** DIPLO's own search path judges a signal by its measured size: 8 to 22.4 Earth radii by the
giant gate list (`calibration/giant_gates_v3.yaml` = giant_gates_v2 plus the mirror test), anything else by
`periodic_gates_v10` as before; real and upside-down light curves alike (diplo
[PR 167](https://github.com/derek/diplo/pull/167), commit `2cb8a828de37777816ae61722afdf55d331dd862`, config `quick@10`).
**Comparison line:** `quick@9` from the same DIPLO commit: every signal judged by `periodic_gates_v10`. The two
configs differ only in the `giant` cutoff file, so the pairing is strict: same code, same light curves, same search,
same measurements, same deep tests; only which gate list judges a giant-sized signal differs. Config numbers may be
renumbered when the branch is rebased; the comparison stays "the config with giant_gates_v3 vs the same config
without it".

**Why this set can see it.** Group `single` has 60 confirmed giant planets (21 never used, 39 from the development
half) against 60 giant-sized and 6 oversize confirmed false positives, plus small and mid strata where nothing
should move. What was known when this was written: only spent set B's development numbers (giant planets passing
the quick tests 4 -> 34 of 55, giant-sized false positives 3 -> 13 of 46; about a quarter of giants expected kept
after the deep tests). DIPLO main reads TESS-SPOC full-frame light curves only, so stars with only 2-minute or QLP
data come out `not_settled` on both lines until Cadence ships; the tag `ffi_2plus` line shows the stars it can read.

## What is run

- **Headline mode `search`** (the change is in the search path). On each star DIPLO's periodic search runs once,
  real and upside-down (the search does not depend on the gate lists). Then each line vets and judges the peaks
  with its own config, as `diplo TIC...` does: `pipeline.triage_star` (real and upside-down, `giant=` the config's
  giant list or none), the star's own chance levels (`pipeline.null_cutoffs`), `pipeline.candidate_rows`.
  `G0_stat` is included (the signal must be above the star's chance level); only `G0b_known` and `G0b_tce` are
  left out (every star is a TOI). Every candidate within 1% of the TOI period that passes every quick gate gets the
  deep tests (`deep_tests_v14`, no TRICERATOPS). **Call:** `kept` if such a candidate passes the deep tests; `kept`
  with first_failed_gate `period_x2` / `period_half` if only a candidate at twice / half the period does;
  `ruled_out` with the first failed gate or test of the best-matching candidate; `ruled_out` / `missed_period` if
  no candidate is near the TOI period; `not_settled` for anything unmeasured, a crash, an outage, a timeout, a star
  the release cannot read, or a TOI period outside the search's own range. "Kept" means "survives the quick gates
  and the deep tests without TRICERATOPS", not Vetted.
- **Secondary mode `given`** (reported, never used to rescue a missed mark): the TOI period and duration go to
  `vet.measure` (`mode: given`) and the signal is judged by `gates.route` with each line's lists (before: periodic
  only; after: periodic or giant_gates_v3 by size), with `G0_stat`, `G0b_known`, `G0b_tce` and `G1_mirror` left out
  (a handed-over period has no search score to compare upside down, as in sets A to C), then the deep tests. Unlike
  sets A to C's given-mode graders, nothing routes by size on the before line: it is judged as DIPLO's own search
  path judged signals until now.
- **Shortcut, declared now:** where a star's matched signal has the same measurement record and passes the quick
  gates on both lines, the deep tests run once and serve both lines (same code, same input, same cutoffs).
- `other_signals_kept` (multi group, recorded, not scored here): the number of the star's other candidates that
  pass every quick gate above the chance level, counted at the quick-test level only.
- Every star is run (all 281); the `multi` group's calls are recorded and not scored, and that group stays unspent.
- Data: the run's own download folder, shared by both lines; on an archive outage each file is tried on DIPLO's
  mirrors; if all fail the star is `not_settled` and the copy tried is named.
- Runs in Transit Trials GitHub Actions (`.github/workflows/blind-d-lifeboat.yml`), 8 shards, from `data/sample.csv`
  only (no groups, strata, tags or labels).

## Pass marks

1. **Headline:** confirmed planets kept in stratum `giant`, `search` mode, go up, paired: more newly kept than lost,
   with an exact sign test p under 0.05 (six or more gained if none is lost). Never-used and development-half
   giants are reported apart; never-used giants kept must not go down. Without p under 0.05 the release notes say
   "no gain shown on this set".
2. **False positives:** giant-sized and oversize false positives kept (`size:giant_or_oversize`, 66 stars) rise by
   at most 5, and the share of giant planets kept after must be higher than the share of giant-sized false positives
   kept after. Reported with Wilson ranges before and after.
3. **No loss elsewhere:** strata `small` and `mid` lose no kept planet (kept before, not kept after), and their
   false positives kept do not rise by more than 1. A signal there can move only if it measures giant-sized or the
   star's chance level changed; any move is counted. `small` reports its `not_settled` count apart (the shape test
   is not changed by this release, so no fall is expected).
4. **No false positive reaches Strong candidate:** TRICERATOPS (repeated runs, mean and range, with the line "assumes
   the dip is real and a typical target") on every false positive kept after whose call changed, checked once the
   calls are in.
5. **Chance levels:** the number of stars whose chance level differs between the lines (an upside-down giant-sized
   signal passing every other gate) is reported from the raw file.
6. **Everything reported:** every stratum and tag, both classes, both modes, not-settled counts, Wilson 95% ranges,
   flips both ways, first failed gates, the `ffi_2plus` line, never-used and development-half planets apart.

If mark 1 fails the change is reported as "no measurable gain on this set". If mark 2 or 4 fails the release is
held and Derek decides. If mark 3 fails the release is "not as intended" on that mark and the coordinator decides
under the ship-if-net-better rule, with a deeper look queued. Nothing here edits a shipped or registered file: a
problem this grade shows is fixed on other stars, and this set cannot grade that fix.
