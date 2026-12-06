# How to grade a release on fresh blind set B (read once, follow exactly)

**In short.** The set is 158 real TOIs (78 confirmed planets, 80 confirmed false positives) with blind ids FB2-001 to
FB2-158. The answers are sealed. You run DIPLO on every star, write one call per star, and hand the calls to
`scripts/score.py`. You get totals, never star names. The set grades three releases, once each per mode: **0.10**
(hold-out "not measured"), **0.11** (2019-20 exposure times), **0.13** (2-minute and QLP light curves). Then it is spent.

## Before the run (step 1: write the pass marks)

1. Write `plans/plan_<release>.md` **before** running anything: the headline mode (`given` or `search`), which counts
   must improve and by how much, which must not get worse, and what is reported either way. Starting points:
   - **0.10**: real planets that the hold-out test *fails* goes down on stars with the gap tag (`tag:ffi_gap_year`),
     reported from the `holdout` column; false positives the hold-out test fails does not go down by more than the 95%
     range allows; planets kept does not fall anywhere. If Derek lets the hold-out judge, the kept counts also count.
   - **0.11**: planets kept on `tag:any_ffi_14_26` goes up or stays (paired sign test), stars without sectors 14-26
     (`tag:no_ffi_14_26_with_ffi`) do not move at all (a move there means the change leaked), false positives kept does
     not rise by more than the 95% range allows. Report the shape and density test outcomes too: this release changes
     a fit, not a gate.
   - **0.13**: `other_lc` planets kept and false positives let through, each with its Wilson range (most were "not
     settled" before); stars that already had full-frame data do not lose a kept planet; which light curves were read
     is reported per star (`lc_source`).
   - Every release: no false positive reaches *Strong candidate*.
2. Register it: add `release,plan_sha256,registered_utc` to `prereg/GRADING_PLANS.csv` in a commit or PR, then run.
   `score.py` refuses a plan whose hash is not registered.

## The two modes

- **`given`** (as set A and TTS-0057): the TOI period, epoch and duration from `data/sample.csv` are handed to the
  vetting step (`vet.measure`, `mode: given`). The search score gate `G0_stat` and the "already on a NASA list" gates
  `G0b_known`, `G0b_tce` are left out; every other gate and test runs. Strict pairing: same data, same measurements,
  only the judging changes. It cannot see a change to the search itself.
- **`search`**: DIPLO's normal periodic search runs on the star's light curve as in a hunt, with every gate including
  `G0_stat`; only `G0b_known`, `G0b_tce` are left out (every star here is on that list). *Kept* means a signal that
  reaches Vetted or Strong candidate (or passes every cheap gate, for a cheap-gate grade) with a period within 1% of the
  TOI period. A kept signal at 2x or 1/2 the TOI period is written as `kept` with `first_failed_gate` = `period_x2` or
  `period_half` so the score can count it separately; a kept signal at any other period does not count as finding the
  TOI (write `ruled_out`, `first_failed_gate` = `missed_period`) and the extra signal is listed in a notes column.
  Use the search's own period range; a TOI outside it is `not_settled` (`first_failed_gate` = `outside_search_range`).

The plan names the headline mode. Run the other mode too when time allows; it is reported, never used to rescue a
missed pass mark. A release that touches the search score must use `search` as its headline.

## The run

3. Install the release under test and the release before it, each from its pinned wheel, in separate environments,
   with the **same data cache**. Local saved data first (rule of 6 Dec 2026), then the archives.
4. Inputs: `data/sample.csv` only. It has no stratum, tag or label; do not look up the TOIs or their dispositions, and
   do not use anything about a star to choose a setting.
5. Cheapest gates first; deep tests on every star no cheap gate ruled out. Real data only. If the deep tests cannot be
   run for the whole set in time, grade the **cheap-gate call** for every star and say so in the plan; never grade a
   part of the set.
6. Calls: `kept`, `ruled_out`, or `not_settled` (anything unmeasured, a crash, an outage or a timeout: **never a pass,
   never dropped**). Save `runs/<release>/calls_<mode>_<release>.csv` with columns `blind_id, call,
   first_failed_gate, holdout, lc_source` (`holdout` = pass, fail, not_measured or not_run; `lc_source` = which light
   curves were read, e.g. `tess-spoc`, `spoc-2min`, `qlp`), and `provenance.json` next to it (`tools/provenance.py`;
   pinned DIPLO version, config, model id). TRICERATOPS stars: mean and range of repeated runs as usual.
7. If a star's data cannot be fetched, try another copy of the same data first (rule of 3 Dec 2026), say which copy was
   used, and only then write `not_settled`.

## Scoring (the only step that opens the key)

```bash
python3 searches/TTS-0199/scripts/score.py --release 0.10.0 --mode given \
    --results runs/0.10.0/calls_given_0.10.0.csv --before runs/0.10.0/calls_given_0.9.0.csv --plan plans/plan_0.10.0.md
```

It prints totals for the four strata and for the tags (gap, sectors 14-26, 2-minute, big star) with Wilson ranges,
hold-out outcome counts, and counts of stars that flipped with an exact sign test. It writes `totals.json` and a
per-star file to the project folder `blind-test/FBS-B/graded/<release>-<mode>/`.

## Rules that keep the set honest

- **One grade per release and mode.** The tool refuses a second.
- **Totals only until 0.13 is graded.** Nobody designing 0.11 or 0.13 opens an earlier `per_star.csv` or looks at which
  stars flipped. If anyone does, say so in the report and treat the later grades as leads, not results.
- **No tuning, ever.** Not on a gate, a cutoff, a cleaning window, an exposure table or a light-curve choice. A problem
  a grade shows is fixed on other stars, and this set cannot grade that fix.
- **Report everything.** Every stratum and tag, both classes, both modes run, misses included, with the 95% range on
  fractions; the spread between old and new next to the statistical error.
- **"Not settled" is not a miss and not a hit**; it is its own count.
- **A rescore after a fix is not a fresh blind test.** Say so in the headline.
- Stars are public TOIs and their labels are public; the answer key and the frozen inputs stay in the project folder.
