# Grading plan: DIPLO 0.8.0 on fresh blind set A (written 5 Dec 2026, before any run on the set)

**Release under test:** DIPLO 0.8.0 = 0.7.1 with periodic_gates_v10 / giant_gates_v3 (flatness size bar 3% -> 10% of
the dip; diplo docs/FLATNESS.md). **Comparison line:** 0.7.1 (periodic_gates_v9 / giant_gates_v2).

## What is run

- Cheap-gate call only, for every one of the 140 stars (GRADING.md step 6 allows this; the deep tests with
  TRICERATOPS for 140 stars x 2 releases do not fit). Called *kept* = every cheap gate passes; *ruled_out* = any cheap
  gate fails; *not_settled* = anything unmeasured, a crash or an outage. So "kept" here means "survives the cheap gates",
  not Vetted, and no star can reach Strong candidate in this grade.
- One vet record per star (diplo `vet.measure` with the TOI period, duration and epoch as given, `mode: given`), judged
  by both releases' gate files. The measuring code is the same in 0.7.1 and 0.8 (0.8 changes one cutoff file), so this
  is the strictest pairing: same data, same cache, same numbers, only the gate differs. Gates left out: G0_stat,
  G0b_known, G0b_tce. Giant-sized signals (G3_size 8-22.4 Earth radii) judged by the giant gates, as TTS-0057.
- Runner: diplo-0.8/blind/run_fbsa.py in the project folder (copied to the search folder with the calls).

## Pass marks

1. **Must improve:** planets kept on `big_star` + `long_transit` stars goes up: at least 3 newly kept with none lost
   (the change only loosens one gate, so a paired gain cannot be offset; 8 long-transit planets is a small stratum, so
   the GRADING.md starting point of 8 is out of reach by construction and p < 0.05 needs at least 5 flips one way).
   Reported with the exact sign-test p either way.
2. **Must not get worse:** planets on `ordinary` stars kept: none lost. (Loosening a gate cannot lose a star in a
   cheap-gate call; a loss would mean a bug, and stops the release.)
3. **False positives:** false positives kept may rise by no more than 3 of 60 (about the 95% range on 60). Exact
   counts reported.
4. Everything is reported: every stratum, both classes, not-settled counts, Wilson 95% ranges, flips both ways.

If mark 1 is missed, 0.8 still keeps its planted-fake result but the blind grade is reported as "no measured gain on
real planets", and Derek decides whether it ships. If mark 2 or 3 is missed, the release is held.
