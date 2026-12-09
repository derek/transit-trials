# Grading plan, version 2: LEO-Vetter's flag is shown, not judged (DIPLO release "Referee") on fresh blind set E

**Why a version 2 (written 8 Dec 2026, about 9 PM Pacific).** Version 1 (`plan_referee_giant.md`, registered 7:45 PM)
copied Behemoth's shortcut: the deep tests run once per matched signal and serve both lines. For Behemoth both lines use
the same deep cutoff file; for Referee they do not, so the shortcut would have given both lines the same deep verdict and
hidden the change entirely. The first run (Transit Trials Actions run 48225199560) was cancelled before it finished; no
call file was downloaded, nothing was scored and no per-star result was read, so this grade is still unspent. The runner
now keys the shortcut on the deep cutoff file as well. A review also found the count overstated what the change can gain
(13 planets "ruled out by LEO-Vetter alone", but 7 of those were also held back by another test that was not measured);
the corrected count is below. The pass marks are word for word those of version 1. Version 1 is superseded; score with
this file only.

Kept outside `searches/TTS-0231/` for the same reason as the Behemoth plan (the search-number check treats any file added
there as a new search; the runner is `tools/blind_runs/behemoth/`, used unchanged with its `before` and `after` inputs).
Written 8 Dec 2026 (about 7:45 PM Pacific), before any run of this change on set E. The scorer's release key is `referee`.
Grade 2 of ten for group `giant`, mode `search`.

Groups graded: giant

**Item under test:** `calibration/deep_tests_v17.yaml` (derek/diplo [PR 229](https://github.com/derek/diplo/pull/229);
configs `quick@16` and `full@16`) = deep_tests_v16 with `vet.leo` moved from `kill_tests` to `record_only_tests`: the
LEO-Vetter flag is still run and shown but no longer rules a signal out or holds one back. No number changes. Its idea
file `docs/ideas/leo-vetter-rules-out-planets.md` holds the same marks, written before this plan.
**Comparison line:** `quick@15` from the same DIPLO commit (deep_tests_v16). The two configs differ only in the `deep`
cutoff file, so the pairing is strict: same code, same light curves, same search, same measurements. Config numbers may
be renumbered when the branch is rebased onto the releases ahead of it (Peel, Behemoth); the comparison stays "the
config with deep_tests_v17 vs the same config with deep_tests_v16", and the run then names both by label.

**Why this set.** The count that motivated the change used the saved given-period runs of spent sets B and D
(`scripts/referee_count.py` in derek/diplo): LEO-Vetter ran on 157 planets and 37 false positives. It flagged 15 planets:
6 passed every other test and quick gate (v17 keeps them), 7 were also held back by another test that was not measured
(still not settled under v17) and 2 failed another test. It flagged 9 false positives: 8 failed another test and 1 was
also held back by a test that was not measured, so v17 lets none of them through. LEO-Vetter could not run on 2 planets
and 2 false positives; under v17 that no longer holds them back, but each has another unmeasured or failed test. Set E group `giant` is the only
unspent group with power (161 confirmed giants, 60 giant-sized and oversize false positives); `small` has 19 planets and
`multi` 12 and are recorded, not scored; no never-used false positives are left for any other set (SUPPLY.md, 7 Dec).
Behemoth's grade 1 on this group has been read; no per-star result of it is used here. What was known when this was
written: the two counts above and nothing from set E; the share of set E stars LEO-Vetter flags was not looked at.
**Forecast, said now:** on the count above about 4% of planets that reach the deep tests (6 of 157) are kept only
because of this change. On this group that is below the headline bar of six more planets kept, so a miss is the more
likely outcome. The bar is not lowered to fit the forecast.

## What is run

Exactly as `searches/TTS-0231/GRADING.md` and the Lifeboat plan (`searches/TTS-0228/plans/plan_lifeboat_single.md`):

- **Headline mode `search`.** The periodic search runs once per star, real and upside-down. Each line (`quick@15`,
  `quick@16`) vets and judges the peaks with its own config (`pipeline.triage_star`, the star's own chance levels,
  `pipeline.candidate_rows`); only `G0b_known` and `G0b_tce` are left out. Every candidate within 1% of the TOI period
  that passes every quick gate above the chance level gets the deep tests (no TRICERATOPS). **Call:** `kept` if such a
  candidate passes the deep tests (at twice or half the period: `kept` with first_failed_gate `period_x2` / `period_half`);
  `ruled_out` with the first failed gate or test of the best-matching candidate or `missed_period`; `not_settled` for
  anything unmeasured, a crash, an outage, a timeout, a star the release cannot read, or a period outside the search range.
- **Secondary mode `given`** (reported, never used to rescue a missed mark): the TOI period and duration go to
  `vet.measure`; each line judges by `gates.route` with its lists; `G0_stat`, `G0b_known`, `G0b_tce`, `G1_mirror` left out.
- **Shortcut, declared now:** where a star's matched signal has the same measurement record, passes the quick gates on
  both lines and both lines name the same deep cutoff file, the deep tests run once and serve both lines. For this grade the
  deep files differ (v16 and v17), so every matched signal's deep tests run once per line.
- Every star is run (all 261); the `small` and `multi` groups' calls are recorded, not scored, and stay unspent.
- Data: the run's own download folder shared by both lines; on an outage each file is tried on DIPLO's mirrors first.
- TRICERATOPS, label-blind, on every star kept after and not kept before (repeated runs; mean and range, with the line
  "assumes the dip is real and a typical target"), added to the calls as the `tier` column before scoring
  (GRADING.md, "TRICERATOPS on newly kept stars, without opening anything"). Runs in GitHub Actions
  (`.github/workflows/blind-e-behemoth.yml, started with `diplo` = the Referee commit, `before` = quick@15, `after` = quick@16`, 12 shards, from `data/sample.csv` only).

## Pass marks

1. **Headline:** confirmed planets kept in group `giant`, `search` mode, go up, paired: at least 5 more newly kept
   than lost, with the scorer's exact sign test p under 0.05 (six or more gained if none is lost).
2. **No planet pays for it:** at most 1 planet kept on the before line and not on the after line.
3. **False positives:** giant and oversize false positives kept after at most kept before + 1, and none reaches *Strong
   candidate* (tier column, TRICERATOPS label-blind on every newly kept star).
4. **Reported either way, with Wilson 95% ranges:** planets and false positives kept, not settled and ruled out, both
   lines; by source (`fresh`, `light`, `dev_half`) and by tag; the same in given mode; the small and multi groups' calls
   recorded and not scored; how many newly kept stars had a LEO-Vetter "false alarm" flag, a "false positive" flag, or
   neither (from the raw file).
5. Deep scorecard never worse (the release bot's, separate from this set).

If mark 1 fails the release does not ship as it is ("no measurable gain on this set"); the idea file keeps the count,
and a per-kind rule waits for a larger sealed set. If mark 2 fails the coordinator decides under the ship-if-net-better
rule, with a deeper look queued. If mark 3 alone fails the release stays a draft and Derek decides. Nothing here edits a
shipped or registered file.
