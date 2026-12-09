# TTS-0268: Does the third star of a triple dim the light when it crosses in front of the inner pair?

**Result: no dip, and almost no test. Of 129 predicted crossing windows in 20 triple-star systems, only 6 had enough
TESS coverage to look at; all 6 were flat, but only 2 of them (in 2 stars) came from a light curve clean enough to show a
1% dip. No candidate.** Run 9 Dec 2026, about 7:40-8:10 PM Pacific (hourly slot, queue file Q-0014). Written by Claude
(`claude-sonnet-5-5`); the README was written by the same session, not by the Platform write-up tool.

## In plain words
In a triple-star system the outer star circles the close pair. Twice per outer orbit it lines up with the pair as seen from
Earth, once in front and once behind. If we happen to look edge-on, the front crossing should dim the pair a little for
hours. We fitted each system's outer orbit from eclipse timing (TTS-0074), predicted when those two alignments happen and
looked in TESS at those dates. This is a long shot: the outer orbit must be almost exactly edge-on.

## How
- DIPLO **0.17.0**, release commit `bbeb77b7d475a66dd27d751005e67b4a0cf7ec26` (`hunt_diplo.py show`, source `pypi-latest`).
  Light curves: TESS-SPOC from the shared cache. Script: `scripts/crossing.py`.
- Sample: the 20 systems of TTS-0074's timing fits (`searches/TTS-0074/data/fits/`) with a well-constrained outer orbit
  (period error under 5%, eccentricity under 0.9, period under 1.3 times the TESS span, at least 60 eclipse times).
  Carousel, Metronome and Jitter are not in it: one outer orbit does not fit their timing (TTS-0265), so their crossing
  times are **unmeasured**. The three-star model on their case pages was not used.
- The two alignments are where the true anomaly plus the periastron angle is 0 or 180 degrees (labelled A and B; I did not
  work out which one is the front crossing, so both count). Window = plus or minus (3 days + 2 times the period error),
  at most 15 days, because the fitted timing carries that much uncertainty (the fit's periastron time error was not saved).
- The pair's own eclipses and spots are removed by folding each sector on the pair's period and dividing by the
  folded median (v1). v2 also subtracts a 3.1-day running median to remove slow drifts. Both give the same windows and
  verdicts (`data/v1`, `data/v2`); v2 is used for the table.
- **Lead rule, written before any result** (top of `scripts/crossing.py`): a window is a dip only if its deepest 12-hour
  running mean beats the largest value from the **upside-down copy** (the highest brightening, 300 random windows of the same
  star) and is at least 0.05%. A window with under 60% coverage is **unmeasured**. A star where fewer than 3 in 4 planted
  0.5-day, 1% dips come back is too noisy to tell (**unmeasured**).
- **Planted fakes:** 0.5-day box dips of 0.1%, 0.3% and 1% put at random times, 40 tries each (`data/summary.csv`).

## Results (`data/summary.csv`, `data/v2/res_<TIC>.json`)
- 129 predicted windows (2 per outer orbit, all orbits in the TESS span); **123 have too little TESS coverage**:
  the dates fall in gaps between sectors. Unmeasured, not a pass.
- 6 windows measured, in 4 stars; **none showed a dip**:
  - TIC 164784457: 1 window flat; planted 1% dips back 25 of 27 (93%), 0.3% only 2 of 31. Tested for 1% dips or larger.
  - TIC 366972961: 1 window flat; planted 1% dips back 18 of 23 (78%), 0.3% 0 of 23. Tested for 1% dips or larger.
  - TIC 27843942 (1 window) and TIC 427240420 (3 windows): planted 1% dips come back 0 of 30 and 0 of 39 (noisy light
    curves, upside-down limit 1.4% and 1.1%): **unmeasured**, not a pass.
- The other 16 stars: no window with coverage: **unmeasured**.
- A real crossing also needs the outer orbit to be edge-on to within a fraction of a degree, so even a perfect test would
  expect almost none. This run is mostly an honest "TESS has not been looking at the right dates".

## Caveats
- The predicted times lean on the TTS-0074 timing fits; their periastron and period errors (a few days for most) set the
  window, and a wrong outer orbit would shift the crossing outside it.
- Depth sensitivity is poor: only 1% or larger dips are testable in 2 stars. A third star dimming a pair would more often be
  a few tenths of a percent.
- A dip could also hide inside the pair's eclipses (removed by the fold). TRICERATOPS not needed (nothing survived): unmeasured,
  not a pass. Nothing is a planet or a new object; nothing was submitted anywhere.
- The next step, if wanted: use TESS full-frame images or QLP for the dates the 2-minute data missed, and the three-star models for
  Carousel, Metronome and Jitter (queued).

## Hunch
Hunch: none this run.

## Suggested test improvements
none. (The lack of coverage is a data limit, not a weakness of a gate.)
