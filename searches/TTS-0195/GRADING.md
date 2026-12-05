# How to grade a release on fresh blind set A (read once, follow exactly)

**In short.** The set is 140 real TOIs (80 settled planets, 60 settled false positives) with blind ids FB-001 to FB-140.
The answers are sealed. You run DIPLO on every star, write one call per star, and hand the calls to `scripts/score.py`.
You get totals, never star names. Each release is graded once, and the set can grade two releases (0.8, then 0.9).

## Before the run (step 1: write the pass marks)

1. Write the release's pass marks in a short file (`plan_<release>.md`) **before** running anything: which counts must
   improve and by how much, which must not get worse, and what is reported either way. A starting point:
   - 0.8: planets on `big_star` and `long_transit` stars kept goes up (paired sign test p under 0.05, or at least 8
     newly kept with none lost); planets on `ordinary` stars (the control) do not lose any; no false positive reaches
     *Strong candidate*; false positives kept does not rise by more than the 95% range allows (report the exact counts).
   - 0.9: planets on `restless` stars kept goes up the same way; the other strata do not lose any; same false-positive rule.
2. Register it: add a row `release,plan_sha256,registered_utc` to `prereg/GRADING_PLANS.csv` (the SHA-256 of the plan
   file) in a commit or PR, then run. `score.py` refuses a plan whose hash is not registered.

## The run

3. Install the release under test and the release before it (0.8: 0.7.1; 0.9: 0.8), each from its pinned wheel, in
   separate environments. **Do not** run the "before" and "after" with different data caches.
4. Inputs: `data/sample.csv` only (blind id, TIC, period, epoch, duration, depth). It has no stratum or label; do not
   look up the TOIs or their dispositions, and do not use anything about a star to choose a setting.
5. Judged signal: the TOI period given to the vetting step, as TTS-0057 did (`searches/TTS-0057/prereg`: the search
   score gate `G0_stat` and the "already on a NASA list" gates `G0b_known`, `G0b_tce` are left out; every other gate and
   test runs). Cheapest gates first; deep tests on every star no cheap gate ruled out. Real data only; this set has no
   upside-down copies (the false-alarm line is test bench item B's job).
6. Calls: `kept` = Vetted or Strong candidate; `ruled_out` = any test failed; `not_settled` = anything unmeasured, a crash,
   an outage or a timeout (**never a pass, never dropped**). Save `calls_<release>.csv` (`blind_id, call,
   first_failed_gate`) and `provenance.json` next to it (`tools/provenance.py`; pinned DIPLO version, config, model id).
   TRICERATOPS stars: mean and range of repeated runs as usual. If the deep tests cannot be run for the whole set in
   time, grade the **cheap-gate call** for every star and say so in the plan; never grade a part of the set.
7. If a star's data cannot be fetched, try the other copy of the same data first (rule of 3 Dec 2026), say which copy
   was used, and only then write `not_settled`.

## Scoring (the only step that opens the key)

```bash
python3 searches/TTS-0195/scripts/score.py --release 0.8.0 --results calls_0.8.0.csv \
    --before calls_0.7.1.csv --plan plan_0.8.0.md
```

The first grade of a pair needs the "before" calls (the release before it), written the same way, so the paired
comparison is on the same stars. The "before" run is not a grade of its own: it is the comparison line.
It prints totals by stratum and class with Wilson ranges, and counts of stars that flipped (newly kept, no longer kept,
exact sign test). It writes `totals.json` and a per-star file to the project folder `blind-test/FBS-A/graded/<release>/`.

## Rules that keep the set honest

- **One grade per release.** The tool refuses a second.
- **Totals only until the last planned release is graded** (0.8 then 0.9). Nobody designing 0.9 opens 0.8's `per_star.csv`
  or looks at which stars flipped. If anyone does, say so in the report and treat the 0.9 grade as a lead, not a result.
- **No tuning, ever.** Not on a gate, a cutoff, a cleaning window or a TRICERATOPS setting. If a grade shows a problem,
  the fix is designed on other stars and the set cannot grade it (it is spent after the last planned release).
- **Report everything.** Every stratum, both classes, misses included, with the 95% range on fractions; the spread
  between old and new next to the statistical error.
- **"Not settled" is not a miss and not a hit**; it is reported as its own count.
- **A rescore after a fix is not a fresh blind test.** Say so in the headline.
- Stars are public TOIs and their labels are on ExoFOP; the answer key stays in the project folder, never in the repo.
