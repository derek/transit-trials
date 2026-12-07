# How to grade a DIPLO release on fresh blind set E (read once, follow exactly)

**Reusable grading from the start.** Each group has **ten grades per mode**, and the per-star results are sealed until
the group is retired ([docs/BLIND_TESTS.md](../../docs/BLIND_TESTS.md#reusable-grading-from-7-dec-2026)).

**In short.** The set is 261 real TOIs, confirmed planets and confirmed false positives, with blind ids FB5-001 upward
(counts in `data/draw.json`). The answers are sealed. You run DIPLO on every star, write one call per star, and hand
the calls to `scripts/score.py`. You get totals, never star names. The set has three **groups**; a release's plan names
the group it grades, and each group has ten grades per mode.

| Group | What it is for | Stars |
|---|---|---|
| `giant` | giant planets (8 to 30 Earth radii) and giant-sized false positives, mostly two stars eclipsing each other | planets and false positives in strata giant, oversize |
| `small` | planets under 8 Earth radii and mid-sized false positives; **too few stars to show anything but a large change** | planets and false positives in strata small, mid |
| `multi` | stars with two or more listed signals; built for Peel; **12 planets only** | planets only, mostly the weaker signal on their star |

Stars come from three sources, always reported apart (`fresh` = never named before; `light` = lightly touched, see
[docs/BLIND_TESTS.md](../../docs/BLIND_TESTS.md#what-counts-as-used-from-7-dec-2026); `dev_half` = development half of
the November answer key). No never-named confirmed planet was left, so every planet is `light` or `dev_half`; the
false positives are `fresh` or `light`. `tag:lightly_touched` also marks development-half stars that were lightly touched.

## Before the run (step 1: write the pass marks)

1. Write `plans/plan_<release>_<group>.md` **before** running anything. It must contain the line
   `Groups graded: giant`, `Groups graded: small` or `Groups graded: multi` (one group per plan), the headline mode (`given` or `search`),
   which counts must improve and by how much, which must not get worse, and what is reported either way. Starting
   points:
   - **giant:** planets kept goes up on `giant` (and `size:giant_or_oversize`), paired against the release before
     (exact sign test on stars that flipped); false positives kept stays within its 95% range and none reaches *Strong
     candidate*; `tag:ffi_2plus` on its own line.
   - **small:** planets kept and the *not settled* count, paired; only a large change can show on 19 planets, so the
     plan says what it will read from it.
   - **multi:** planets kept goes up, paired; `other_signals_kept` goes up; `tag:weaker_signal` reported apart.
   - Always: never-named, lightly touched and development-half stars reported apart (`fresh`, `light`, `dev_half`; and `tag:lightly_touched`).
2. Register it: add `release,plan_sha256,registered_utc` to `prereg/GRADING_PLANS.csv` in a commit or PR, then run.
   `score.py` refuses a plan whose hash is not registered.

## The two modes

- **`given`** (as sets A, B and C): the TOI period, epoch and duration from `data/sample.csv` are handed to the vetting
  step (`vet.measure`, `mode: given`). `G0_stat` and the "already on a NASA list" gates `G0b_known`, `G0b_tce` are left
  out; every other gate and test runs. It cannot see a change to the search itself.
- **`search`**: DIPLO's normal periodic search runs on the star, with every gate including `G0_stat`; only `G0b_known`
  and `G0b_tce` are left out. *Kept* means a signal that reaches Vetted or Strong candidate (or passes every cheap gate,
  for a cheap-gate grade) with a period within 1% of the TOI period. A kept signal at 2x or 1/2 the period is written
  `kept` with `first_failed_gate` = `period_x2` or `period_half`; a kept signal at any other period does not count
  (`ruled_out`, `first_failed_gate` = `missed_period`, the extra signal in a notes column). Many stars carry other
  planets: a kept signal at another signal's period is still `missed_period` for this star, and is counted in
  `other_signals_kept` instead (multi group: write, for every star, how many kept signals sit within 1% of a period
  other than the sample's, or at 2x or 1/2 of one; `score.py` compares the sum with the key's other listed signals).

The changes this set is likely to grade (the search-mode fix, Peel) act on the search, so **`search` is usually the
headline**; the plan decides and says why.

## The run

3. Install the release and the release before it, each from its pinned wheel, in separate environments, with the
   **same data cache**. Local saved data first, then the archives.
4. Inputs: `data/sample.csv` only. It has no group, stratum, source, tag or label; do not look up the TOIs, their
   dispositions or the star's other planets, and do not use anything about a star to choose a setting.
5. Run **every** star (all 261), even when only one group is graded: the other groups' calls are kept, not scored.
   Cheapest gates first; deep tests on every star no cheap gate ruled out. Real data only. If the deep tests cannot be
   run for the whole set in time, grade the **cheap-gate call** for every star and say so in the plan; never grade a
   part of the set.
6. Calls: `kept`, `ruled_out`, or `not_settled` (anything unmeasured, a crash, an outage, a timeout, or a star the
   release cannot read: **never a pass, never dropped**). Save `runs/<release>/calls_<mode>_<release>.csv` with columns
   `blind_id, call, first_failed_gate, other_signals_kept, lc_source`, and `provenance.json` next to it
   (`tools/provenance.py`; pinned DIPLO version, config, model id).
7. If a star's data cannot be fetched, try another copy of the same data first (rule of 3 Dec 2026), say which copy was
   used, and only then write `not_settled`.

## Scoring (the only step that opens the key)

```bash
python3 searches/TTS-0231/scripts/score.py --release 0.12.0 --groups giant --mode search \
    --results runs/0.12.0/calls_search_0.12.0.csv --before runs/0.12.0/calls_search_0.11.x.csv \
    --plan plans/plan_0.12.0_giant.md
```

It prints totals for the group: by source (never named, lightly touched, development half), by stratum, by listed size, and for the tags
(two or more TESS-SPOC full-frame sectors, weaker or deepest signal on the star, several signals on the star, big star,
long transit), with Wilson ranges and the first failed gate counts, and counts of stars that flipped with an exact sign
test. It writes `totals.json` to the project folder `blind-test/FBS-E/graded/<release>-<group>-<mode>/` and the per-star
lines to the sealed folder `blind-test/FBS-E/sealed/per_star/`, and prints which grade of the ten this was.

## TRICERATOPS on newly kept stars, without opening anything (7 Dec 2026)

A plan that says "no false positive reaches *Strong candidate*" needs TRICERATOPS on the kept false positives, and
nobody may know which stars those are. So the check is run **label-blind**:

1. From your own two call files, list every star that is `kept` now (or, to save time, every star kept now that was
   not kept before; say which in the plan). You know this without the key: it is your own calls, not the labels.
2. Run TRICERATOPS on **all** of them, planets and false positives alike, the same way for each. Do not look anything
   up about them.
3. Add a column `tier` to the calls file: `strong_candidate`, `vetted`, or `not_measured` (TRICERATOPS failed, timed
   out or was not run: never a pass). Leave it empty for stars that are not kept.
4. `score.py` then prints `kept_tiers` for planets and for false positives in every line: how many kept stars of each
   kind reached each tier. That count is the answer to the plan's mark; no star is named.

Adding the tiers after a first scoring run means scoring again, which is one more of the ten grades. Better: finish
TRICERATOPS first and score once.

## Rules that keep the set honest

- **Ten grades per group and mode** (reusable grading, 7 Dec 2026). Every run of `score.py` counts as one, a failed
  or repeated one too; the tool refuses the eleventh. Say "grade N of 10" next to every result.
- **Totals only, for as long as the group is active.** Nobody opens the sealed per-star files or looks at which stars
  flipped. If anyone does, the group is retired on the spot: `python3 tools/blind_budget.py retire
  /mnt/project-files/blind-test/FBS-E <group>-<mode> "why"`. Only a retired group's stars may be studied.
- **No tuning, ever.** A problem a grade shows is fixed on other stars, and this set cannot grade that fix.
- **Report everything**: every stratum and tag, both classes, both modes run, misses included, with the 95% range; never-named,
  lightly touched and development-half stars apart.
- **"Not settled" is not a miss and not a hit**; it is its own count.
- **A rescore after a fix is not a fresh blind test.** Say so in the headline.
