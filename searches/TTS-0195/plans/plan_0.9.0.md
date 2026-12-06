# Grading plan: DIPLO 0.9.0 on fresh blind set A (written 6 Dec 2026, before any 0.9 run on the set)

**Release under test:** DIPLO 0.9.0 = 0.8.0 with periodic_gates_v11 (diplo docs/RESTLESS.md): the light-curve cleaning
is chosen at the dip's own time scale. The notch cleaning replaces the running median when it leaves under 0.9 of the
running median's scatter in bins as long as the star's reference dip (before: under 0.8 of the 15-minute scatter).
Every gate and cutoff is the same as v10. **Comparison line:** 0.8.0 (periodic_gates_v10 / giant_gates_v2).

**Why this set can see it.** The grade judges each TOI's own period (`mode: given`, the search score gate left out), so
a change to the search score alone would be invisible here. 0.9 changes the cleaning, which the vetting step uses too,
so the measured numbers (flatness, odd/even, seasons, single-event share, depth) can move. On most stars the cleaning
does not change at all, and those stars must get exactly the same call.

**Who designed it.** The design used planted fakes on NASA leftovers stars (pool rows 1601-2800) and red dwarfs only.
Nobody working on 0.9 has opened 0.8's `per_star.csv`, looked at which stars flipped in 0.8, or looked up any blind
star. The 0.8 grade's totals (planets kept 40 of 80, false positives kept 6 of 60) are known, as GRADING.md allows.

## What is run

- Cheap-gate call for every one of the 140 stars, as for 0.8 (the deep tests with TRICERATOPS for 140 stars x 2
  releases do not fit). *kept* = every cheap gate passes; *ruled_out* = any cheap gate fails; *not_settled* = anything
  unmeasured, a crash or an outage. "Kept" here means "survives the cheap gates", not Vetted, and no star can reach
  Strong candidate in this grade.
- **Two vet records per star**, because the cleaning differs: one with 0.8.0's cleaning judged by 0.8.0's gate files,
  one with 0.9's cleaning judged by 0.9's. Both in the same run, from the same data cache, the same code commit, the
  TOI period, duration and epoch as given. Gates left out: G0_stat, G0b_known, G0b_tce. Giant-sized signals (G3_size
  8-22.4 Earth radii) judged by the giant gates (v2 for both; 0.8.0 ships giant_gates_v2), as before.
- The 0.8.0 calls are re-made in this run (not copied from the 0.8 grade), so before and after share one cache. They
  are also compared with the 0.8 grade's saved calls file as a check that nothing else moved; any difference is
  reported.
- Runner: `runs/0.9.0/run_fbsa.py` (copied with the calls), the 0.8 runner with the two cleanings added.

## Pass marks

1. **Must improve:** planets kept on `restless` stars goes up: at least 3 newly kept, and more newly kept than no longer
   kept (a cleaning change can move a star either way, unlike 0.8's looser gate). Reported with the exact sign-test p
   either way. (GRADING.md's starting point of 8 newly kept is out of reach on 25 restless planets for a change that
   leaves most stars' cleaning alone; p < 0.05 needs at least 6 flips one way.)
2. **Must not get worse:** on `big_star`, `long_transit` and `ordinary` stars, planets kept does not fall; on
   `ordinary` stars (the control) no planet is lost.
3. **False positives:** false positives kept may rise by no more than 3 of 60 (about the 95% range on 60), restless
   false positives included. Exact counts reported.
4. Everything is reported: every stratum, both classes, not-settled counts, Wilson 95% ranges, flips both ways, and
   how many stars changed cleaning.

If mark 1 is missed, 0.9 keeps its planted-fake result but the blind grade says "no measured gain on real planets",
and Derek decides whether it ships. If mark 2 or 3 is missed, the release is held for Derek.

This is the last planned grade of set A (GRADING.md: 0.8 then 0.9). After it, the per-star results may be opened.
