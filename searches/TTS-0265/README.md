# TTS-0265: Eclipse timing round 3: is there a fourth body behind the third stars?

**Result: no second timing orbit in any of the six systems that could be tested, and three systems could not be tested
(unmeasured).** In each tested system the leftover timing wobble after the third star's pull is smaller than the
leftovers of scrambled copies; planted fake wobbles of 0.4 to 3 minutes came back, so wobbles at least that large would
have shown. Run 8 Dec 2026, about 4:40-5:30 PM Pacific, hourly slot (queue file Q-0011). Written by Claude
(`claude-sonnet-5-5`); the README was written by the same session, not by the Platform write-up tool.

## In plain words
When a third star circles an eclipsing pair, the pair's eclipses arrive a little early and then a little late over and
over. We fit that third star's pull, subtract it, and look at what wobble is *left*. A leftover wobble with a different
rhythm would hint at a fourth body. Nothing was left over that is bigger than chance.

## How
- Newest official DIPLO at run time: **0.17.0**, release commit `bbeb77b7d475a66dd27d751005e67b4a0cf7ec26` (`hunt_diplo.py show`,
  source `pypi-latest`; pin 0.15.0). The timing code is TTS-0074's (`searches/TTS-0074/scripts`, unchanged): SPOC 2-minute light
  curves from the shared cache, every eclipse timed again from scratch (`scripts/time5.py`).
- **Lead rule, written before any result** (`scripts/second_orbit.py`): a second orbit counts only if (1) the best sine-wave
  gain over a 90-period scan (30 days to 1.5 times the data span) beats the 95th percentile of 300 null copies (the
  leftovers shuffled in whole-sector blocks, same scan), and (2) a planted wobble of the same size and period comes back
  (within 30% in size, 20% in period) at 2 of 3 phases.
- **Sensitivity:** planted wobbles of 0.1 to 3.2 minutes at 150, 400 and 900 days into shuffled leftovers; the table gives the
  smallest size recovered at 2 of 3 phases (a planted wobble must also beat the null).
- The first orbit is a light-travel-time orbit (TTS-0074's model) started from the TTS-0074 fit; for the four known
  triples it was started from the case page's outer period (not a new fit of the three-body model).

## Results (`data/summary.csv`, `data/results/<TIC>.json`)

| System | Eclipse times | First orbit | Leftover rms (min) | Best leftover gain | Null 95th pct | Smallest planted wobble back (150 / 400 / 900 d) | Verdict |
|---|---|---|---|---|---|---|---|
| Chorus, TIC 470124714 | 101 | 765 d | 0.61 | 1.8 | 10.5 | 0.4 / 0.8 / 0.4 min | no second orbit |
| BD+81 47, TIC 396486931 | 404 | 581 d | 2.16 | 5.2 | 151.9 | 1.6 / 1.6 / 3.2 min | no second orbit |
| V919 Cep, TIC 434437489 | 168 | 682 d | 0.32 | 2.9 | 14.6 | 0.8 / 0.4 / 0.4 min | no second orbit |
| HD 210055, TIC 270204401 | 154 | 1,342 d | 0.63 | 8.5 | 538.3 | 0.8 / 0.8 / 0.8 min | no second orbit |
| HD 228426, TIC 312230566 | 190 | 517 d | 2.11 | 1.2 | 678.7 | none / 1.6 / 3.2 min | no second orbit (weak test) |
| Trinity, TIC 167304040 | 141 | 2,409 d | 0.32 | 19.8 | 25.6 | 0.4 / 0.4 / 0.4 min | no second orbit |
| Carousel, TIC 300560295 | 165 | (6,617 d, fit poor) | 18.7 | n/a | n/a | none | **unmeasured** |
| Metronome, TIC 55369219 | 367 | (620 d, fit poor) | 50.1 | n/a | n/a | none | **unmeasured** |
| Jitter, TIC 167208380 | 58 | (895 d, fit poor) | 18.4 | n/a | n/a | none | **unmeasured** |

"Gain" is a chi-square improvement (units of the scaled timing errors); `second_orbit.py` prints the full record.

- **Unmeasured (3):** a single light-travel orbit does not describe Carousel, Metronome or Jitter (leftovers of 18 to 50
  minutes): their eclipses need the full three-star gravity model of their case pages, which this run did not refit. Their
  fourth-body test would have to run on that model's leftovers. This is not a pass.
- **HD 228426 and BD+81 47:** the first orbit leaves about 2 minutes of scatter, bigger than HD 228426's own 1.4-minute swing; the test
  can only see wobbles of 1.6 minutes or more there. Treat both as weakly tested.
- Trinity's best leftover (19.8, at 150 days, 0.17 minutes) is below its null cutoff of 25.6.

## Caveats
- **Gaia DR4 comparison not done in this run.** The queue file asked to check each timing orbit against its Gaia DR4 orbit or
  acceleration, and to rescan the wrong-valley periods (160 periods) for the four stars not rescanned in TTS-0074. Neither was
  done: **unmeasured**. They are queued again (new queue file).
- The null shuffles whole-sector blocks of the leftovers; with only 7 to 13 sectors per star that gives few distinct
  arrangements, so the null cutoff is rough (it varies from 10 to 680 across stars).
- A first orbit with 7 free numbers fitted to a handful of sectors can soak up a fourth body's signal; a negative here
  only excludes wobbles larger than the planted sizes in the table.
- TRICERATOPS was not needed (nothing survived to vet): unmeasured, not a pass. No planet candidate; nothing here is a new
  object. Nothing was submitted anywhere.

## Hunch
Hunch: none this run.

## Suggested test improvements
none.
