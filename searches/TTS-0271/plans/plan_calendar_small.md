# Grading plan: Calendar on Kepler, group `small` (blind set F)

Groups graded: small

Group `small`: 108 confirmed planets (70 under 4 Earth radii, 38 from 4 to 8) and 100 confirmed false positives under 8
Earth radii. The main group of this set. Grade 1 of ten for `small` in each mode.

## Pass marks

1. **Headline:** planets kept, `search` mode, go up, paired: at least 5 more newly kept than no longer kept, with the
   scorer's exact sign test p under 0.05.
2. **No planet pays for it:** at most 2 planets kept before and not after, `search` mode.
3. **False positives:** false positives kept after at most kept before + 5 (of 100), `search` mode. No star can reach
   *Strong candidate* here (TRICERATOPS not measured); reported as such.
4. **Reported either way, with Wilson 95% ranges:** kept, ruled out and not settled for both classes and both lines, by
   stratum (small, mid), by listed size, and false positives by the Kepler team's reason (eclipse, centroid, not
   transit-like); the same in `given` mode; the first failed gates left; how many stars were not settled and why.

## What is run (the same for the three groups of this release)

Written 9 Dec 2026, about 6:30 AM Pacific, before any DIPLO run on set F's sealed stars. The scorer's release key is
`calendar` (the roadmap gives a version only when a change ships).

**Item under test:** Calendar (derek/diplo [PR 245](https://github.com/derek/diplo/pull/245), idea file
docs/CALENDAR.md): `G1_seasons` judges only seasons in which a real dip would show (expected signal-to-noise at least 4),
and with fewer than two such seasons it asks that the first and the second half of the transits each show the dip at
signal-to-noise above 2. `calibration/periodic_gates_v13.yaml` = v12 with that one line changed; config `quick@17`.
**Comparison line:** `quick@16` (periodic_gates_v12) from the same commit. The two configs differ only in that line, so
the search, the light curves and every measurement are the same on both lines.
**Code:** Calendar's commit 5356831 merged with the Kepler reader's commit dd2da12 (derek/diplo
[PR 237](https://github.com/derek/diplo/pull/237), "Lookback"); the run names both commits.

**Why this set, and what was known.** Kepler watched each star almost without a break for four years, so most Kepler
stars are one "season", and v12's "seen in at least two seasons" cannot pass there. On the open development half of this
set (155 stars, `blind-test/FBS-F/dev/`; TT runs 48264467173 and 48264470766), with the period given, planets with no
test outside its cutoff went from 17 to 44 of 75 (27 gained, none lost) and false positives from 1 to 3 of 80; in search
mode planets kept went from 17 to 45 of 75. Calendar was built on TESS (Trackway 7, set B); no sealed set F star was looked at.

- **Headline mode `search`.** The periodic search runs once per star on its Kepler/K2 long-cadence light curve, real and
  upside-down. Each line vets and judges the peaks with its own config (`pipeline.triage_star`, the star's own chance
  levels, `pipeline.candidate_rows`); only `G0b_known` and `G0b_tce` are left out. Every candidate within 1% of the
  Kepler period (or at twice or half of it) that passes every quick gate above the chance level gets the deep tests.
- **Secondary mode `given`** (reported, never used to rescue a missed mark): the Kepler period and duration go to
  `vet.measure`; `G0_stat`, `G0b_known`, `G0b_tce` and `G1_mirror` left out.
- **What `kept` means on Kepler (declared now).** DIPLO's tests that read TESS images (`pixel.host`, `pixel.centroid`,
  the aperture tests) and TRICERATOPS cannot run on a Kepler light curve: they are *not measured* for every star on both
  lines. `pixel.host` is a kill test, so a strict call would make every star `not_settled` and the grade could show
  nothing. Here `kept` = every quick gate and every deep test that can run on Kepler passed (`stellar.density_match`,
  `shape.radius_ratio`, `vet.leo`, the Gaia rule-out tests); the image tests are left out of the call on both lines
  and recorded. Any other test not measured, a crash, an outage, a star with no TIC id or a period outside the search
  range is `not_settled`, never a pass. A kept Kepler star is at most *Weak candidate*.
- **TRICERATOPS (tier column):** not measured on Kepler (it needs the TESS pixels of the dip, and the dip here is
  Kepler's). Every kept star gets tier `not_measured`; no star can reach *Strong candidate* in this grade, and the
  false-positive mark below says so instead of pretending to test it.
- Every star is run (all 386); one run serves the three group plans; each group's scoring counts as one of its ten grades
  per mode. Shortcut: where a matched signal has the same measurement record on both lines, the deep tests run once.
- Data: one download folder for both lines; archive.stsci.edu first, the AWS copy of the same files when it fails
  (the reader records which). Runs in GitHub Actions (`.github/workflows/blind-f-calendar.yml`, 24 shards, from
  `data/sample.csv` only; runner `tools/blind_runs/calendar_kepler/run_grade.py`). A trial on 2 stars (workflow input
  `limit`) checks the runner first; its calls are thrown away, never scored.

If a headline mark fails, Calendar does not ship on the strength of this set ("no measurable gain on Kepler"); it is
fixed on other stars, never on these. If only a false-positive mark fails, the coordinator decides under the
ship-if-net-better rule, with a deeper look queued. Deep scorecard never worse stays the release bot's separate check.
