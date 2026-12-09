# Grading plan: a one-season star judged on the halves of its transits (DIPLO release "Behemoth") on fresh blind set E

Kept outside `searches/TTS-0231/` because the search-number check treats any file added there as a new search (8 Dec 2026; the runner is `tools/blind_runs/behemoth/`). Written 8 Dec 2026 (about 3:35 PM Pacific), before any run of DIPLO on set E. The scorer's release key is `behemoth`
(the roadmap gives a version number only when a change ships). Grade 1 of ten for group `giant`, mode `search`.

Groups graded: giant

**Item under test:** a signal judged by the giant gate list (8 to 22.4 Earth radii) whose star TESS watched in one
stretch (exactly one season with enough in-transit points) is judged on the first and the second half of its transits,
each needing signal-to-noise above 2, instead of failing "seen in at least 2 seasons"
(`calibration/giant_gates_v4.yaml` = giant_gates_v3 with that one line changed; derek/diplo [PR 224](https://github.com/derek/diplo/pull/224),
branch commit named in the run; configs `quick@16` and `full@16`; its idea file docs/ideas/giant-planets-lost-after-routing.md
holds the same marks, written before this plan).
**Comparison line:** `quick@15` from the same DIPLO commit (giant_gates_v3). The two configs differ only in the `giant`
cutoff file, so the pairing is strict: same code, same light curves, same search, same measurements, same deep tests.
Config numbers may be renumbered when the branch is rebased onto the releases ahead of it; the comparison stays "the
config with giant_gates_v4 vs the same config with giant_gates_v3".

**Why this set.** Group `giant` has 161 confirmed giant planets (the only group on this set with power) against 60
giant-sized and oversize confirmed false positives. Set D's group `single` was used to grade Lifeboat; set B is spent and
is where the rule was diagnosed. What was known when this was written: set B's development numbers (known giants passing
the quick tests 33 -> 39 of 54, giant-sized false positives 11 -> 17 of 46, before the deep tests) and two hot Jupiters
(WASP-22 b, WASP-44 b); the one-season share of this set's stars was not looked at.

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
- **Shortcut, declared now:** where a star's matched signal has the same measurement record and passes the quick gates
  on both lines, the deep tests run once and serve both lines.
- Every star is run (all 261); the `small` and `multi` groups' calls are recorded, not scored, and stay unspent.
- Data: the run's own download folder shared by both lines; on an outage each file is tried on DIPLO's mirrors first.
- TRICERATOPS, label-blind, on every star kept after and not kept before (repeated runs; mean and range, with the line
  "assumes the dip is real and a typical target"), added to the calls as the `tier` column before scoring
  (GRADING.md, "TRICERATOPS on newly kept stars, without opening anything"). Runs in GitHub Actions
  (`.github/workflows/blind-e-behemoth.yml`, 12 shards, from `data/sample.csv` only).

## Pass marks

1. **Headline:** confirmed planets kept in group `giant`, `search` mode, go up, paired: at least 5 more newly kept
   than lost, with the scorer's exact sign test p under 0.05 (printed two-sided; six or more gained if none is lost).
2. **No planet pays for it:** at most 1 planet kept on the before line and not on the after line (the star's chance level
   can move when an upside-down signal passes every other test).
3. **False positives:** giant and oversize false positives kept after at most kept before + 2, and none reaches *Strong
   candidate* (tier column).
4. **Reported either way, with Wilson 95% ranges:** planets and false positives kept, not settled and ruled out, both
   lines; by source (`fresh`, `light`, `dev_half`) and by tag (`ffi_2plus`, `lightly_touched`); the same in given mode;
   the number of stars whose chance level differs between the lines (from the raw file); the first failed gates that are left.
5. Deep scorecard never worse (the release bot's, separate from this set).

If mark 1 fails the release does not ship as it is ("no measurable gain on this set"). If mark 2 fails the coordinator
decides under the ship-if-net-better rule, with a deeper look queued. If mark 3 alone fails the release stays a draft and
Derek decides. Nothing here edits a shipped or registered file; a problem this grade shows is fixed on other stars.
