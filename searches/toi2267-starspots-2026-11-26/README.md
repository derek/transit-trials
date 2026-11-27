# Why TOI-2267's planets stayed hidden behind starspots, and the check on the fix (26 Nov 2026)

**In one line:** the star is really two red dwarfs whose spots make two wobbles in the light curve, and only
the stronger one was being removed. With both removed, and a shorter smoothing window on stars that are
spotted most of the time, all three known TOI-2267 signals are found and pass every quality gate (one of
three did before). Nothing in the validation scorecard got worse.

TOI-2267 (TIC 459837008) is a known system from NASA's TOI list: three small transiting signals at 3.495,
2.034 and 2.289 days (TOI-2267.01, .02, .03). It is one of the toolkit's 24 test cases, not a find of this
project.

## What was wrong

Three things, found in this order (`scripts/toi2267_diag.py`, and the per-sector check below):

1. **Two spot clocks.** A spotted star gets a little brighter and dimmer as it spins. This light curve has two
   such wobbles, one every 0.696 days and one every 0.494 days: per sector, the stronger of the two has a
   Lomb-Scargle power of 0.2-0.8, and after removing it the other one stands at up to 0.35. They are not
   multiples of each other, so they are two spinning stars in the same pixel. The starspot filter (PR #41)
   removed only the strongest pattern in each 7-day stretch.
2. **Leftovers a 0.5-day smoothing window cannot follow.** Spots change within a week and in three sectors
   the wobble was too weak to be removed at all. What is left varies over 0.25-0.35 days, faster than the
   running median (0.5 days here) can follow. The planets' own dips kept their strength (9-13 times the noise),
   but the leftover wobble filled the search's period spectrum with bumps, so the planets did not stand out.
3. **The search never added the star's 8 short seasons together at short periods.** Each planet is only a
   ~3-sigma dip per season. This was found independently by the TOI-7709.01 thread and fixed there (PR #53,
   [searches/coherent-range-null-2026-11-26](../coherent-range-null-2026-11-26/README.md)); this folder builds on it.

## What changed (`tools/transit/periodic.py`)

- `remove_rotation` now removes up to 3 spot patterns per 7-day stretch, one after the other, each only if it
  is still a dominant signal (same power cut of 0.2 as before) and not a narrow dip.
- On a star with a pattern removed in at least half of its stretches, `prep` halves the running-median
  window (never below 0.25 days), **only if that shorter window is at most half a spin**. A running median
  can only follow changes slower than itself: on stars spinning in 0.2-0.3 days the shorter window gained
  nothing and cost planted planets (see below), so they keep the normal window.

No cutoff changed and there is no new calibration file. `periodic_gates_v5` stands.

## TOI-2267 before and after

Search score (SDE) against the cutoff of 14.86 for the all-data score. "Before" is main with PR #53.

| Signal | Period (d) | Before: score, gates | After: score, gates |
| --- | --- | --- | --- |
| TOI-2267.01 | 3.495 | found only after refinement; fails a gate | 28.5, passes every quality gate |
| TOI-2267.02 | 2.034 | 9.8, below the cutoff | 19.8, passes |
| TOI-2267.03 | 2.289 | 22.1, passes | 31.6, passes |

Noise per 15-minute point: 0.00185 before, 0.00141 after. Source: `data/toi2267_before.json`,
`data/toi2267_after.json` (`scripts/toi2267_before_after.py`); "fails a gate" for .01 before is from the deep
scorecard of PR #53. After the change the three signals are the three strongest peaks of the whole search.

## Does it help other spotted stars? Planted planets on 39 real fast rotators

39 of the 500 calibration red dwarfs have a spot pattern in at least half of their 7-day stretches
(`data/rotator_scan.json`). One fake planet was planted in each real light curve (period 1-30 days, 1.5-4
Earth radii; `scripts/planted_on_rotators.py`) and counted as recovered when the search's peak at that period
was above its cutoff.

| Version | Recovered above the cutoff (of 39) |
| --- | --- |
| Before (spot filter of PR #41 + all-data score) | 19 |
| First try: 3 patterns + shorter window on every spotted star | 21 (5 gained, 3 lost) |
| Final rule: shorter window only when it is at most half a spin | 21 (3 gained, 1 lost) |

The one remaining loss is borderline (score 1.08 times the cutoff before, 0.90 after; TIC 188768411, a
10.5-day planet). The losses in the first try were on stars spinning in 0.18 and 0.26 days, where the shorter
window flattened about a tenth of a 1.5-hour dip and could not follow the wobble anyway; that is why the
half-a-spin rule was added. The gain is real but small: this is two planets in 39, not a large effect.
Sources: `data/planted_before_after_first_try.jsonl.gz`, `data/planted_final_rule.jsonl.gz`. Removing a
second pattern on its own changed little on these stars; the window does most of the work.

## Upside-down check (false alarms)

The change alters the cleaned light curve of 69 of the 500 calibration stars (`scripts/changed_stars.py`,
`data/null_changed_stars.csv`); the other 431 are bit-for-bit the same, so their upside-down result from
PR #53 stands. Those 69 were searched again upside down with every peak above 12 vetted
(`../coherent-range-null-2026-11-26/scripts/run_null.py`):

| | Signals vetted | Above the cutoff before gates | Pass every gate (false alarms) | One gate away from passing |
| --- | --- | --- | --- | --- |
| Before | 138 | 81 | 0 | 9 |
| After | 145 | 71 | 0 | 10 |

So the cutoffs stay as they are. Source: `data/null_triage.jsonl.gz`, `data/null_cutoffs.json`. As the
PR #53 report says, on these stars the protection comes from the vetting gates, not from the search score.

## Scorecard (real light curves, deep tier)

Known TOIs passing every gate went from 14 to 16 of 24 (the two are TOI-2267.01 and .02); every other number
is unchanged: 22 of 24 found, 59 of 60 planted planets found and 42 passing, no false alarm on 100 upside-down
stars. Full output: `tests/scorecard_baseline_run.json`.

## Limits that remain

- A planet whose period is a whole multiple of the star's spin is removed with the spots: its dips always fall
  at the same spin phase. (A synthetic 3.5-day planet on a 0.70-day spinner vanished in testing. TOI-2267.01,
  at 5.02 spins, drifts enough to survive.)
- Under the shorter window a dip of 1.5 hours loses about a tenth of its depth, and longer dips lose more. It
  applies to about 4% of red dwarfs (21 of 520 here).
- The spot filter of PR #41 also removes a "pattern" from a single 7-day stretch on about 130 of 520 stars,
  often at the 3-day edge of its range (slow trends, not spin). That did no harm in the scorecard; it is noted
  here because those stars are not fast rotators. They keep the normal window.
- Still missed of the 24: TOI-2441.02 and TOI-4572.02, both second, weaker signals in their systems.

## Reproduce

```bash
cd tools
python3 ../searches/toi2267-starspots-2026-11-26/scripts/toi2267_before_after.py .          # TOI-2267 after
python3 ../searches/toi2267-starspots-2026-11-26/scripts/rotator_scan.py OUT.json            # which stars are spotted
python3 ../searches/toi2267-starspots-2026-11-26/scripts/planted_on_rotators.py OUT.jsonl F_final
python3 ../searches/toi2267-starspots-2026-11-26/scripts/deep_scorecard_driver.py --deep --markdown
```
Light curves come through `lccache` (bulk data stays on local disk). The scratch paths at the top of the
planted-planet script need pointing at your own copy of `data/rotator_scan.json`.
