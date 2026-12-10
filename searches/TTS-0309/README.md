# TTS-0309: Third star crossing, again with full-frame light curves (Q-0121, follow-up to TTS-0268)

**Result: still no dip, and still little test. The extra light curves raised the windows we could look at from 6 of 129 to
23 of 155, but only 8 of them (in 5 stars) came from a light curve clean enough to show a 1% dip. All 23 were flat. No
candidate.** Run 10 Dec 2026, about 9:40-10:15 PM Pacific on 9 Dec (hourly slot, queue file Q-0121). Written by Claude
(`claude-sonnet-5-5`), not by the Platform write-up tool.

## Idea, prediction, result
- **Idea:** the outer star of a triple should dim its inner pair when it crosses in front, if we look edge-on. TTS-0268
  found only 6 of 129 predicted crossing dates with 2-minute TESS data.
- **Prediction (written before the run):** adding QLP and newer SPOC sectors turns some of the uncovered windows into
  measurements; windows with no data stay *unmeasured*, never a pass; the three-star systems get their own orbit.
- **Result:** met in part. Measured windows went from 6 to 23 (of 155, because newer sectors lengthen the span).
  Windows measured: 23, dips: 0. Sensitive enough for a 1% dip (3 in 4 planted ones come back): 8 windows in 5 stars.

## In plain words
In a triple-star system the outer star circles the close pair. Twice per outer orbit it lines up with the pair as seen from
Earth. If we look exactly edge-on, the front crossing dims the pair for hours. We predict the dates from each system's
outer orbit and look at TESS on those dates. Most dates still fall in gaps between TESS sectors.

## How
- DIPLO **0.20.0**, release commit `4cf2446a4a6d187f296507717ef3b6b50c4dbc62` (`hunt_diplo.py show`, source `pypi-latest`).
  Script: `scripts/crossing_ffi.py` (TTS-0268's method, `searches/TTS-0268/scripts/crossing.py`, imported unchanged).
- Light curves: per sector TESS-SPOC 2-minute where it exists, else QLP full-frame (10 or 30 minute), from the shared cache
  (`hunt_kit.py`'s QLP bundle); everything binned to 30 minutes after the fold. Newer SPOC sectors (74-75, 80-82 and others)
  are now in the cache and also helped. **TESScut was not used**: QLP already filled the sectors; where neither exists a
  window stays unmeasured (a TESScut pass for the rest is queued).
- 20 systems from TTS-0074's timing fits plus Carousel, Metronome and Jitter with the outer orbit of their three-star models
  (`cases/TTC-0006|0002|0004/orbit-model/data/`: period, periastron time, eccentricity and angle from h2, k2). Window =
  plus or minus (3 days + 2 times the period error + the periastron-time error for those three), at most 15 days.
- **Lead rule, unchanged from TTS-0268** (top of the script): a window is a dip only if its deepest 12-hour running mean beats
  the biggest value of 300 random windows in the upside-down copy, and is at least 0.05%. Under 60% coverage: unmeasured.
  A star where under 3 in 4 planted 0.5-day 1% dips come back: too noisy (unmeasured).
- Planted fakes: 0.5-day dips of 0.1%, 0.3% and 1%, 40 tries each (`data/summary.csv`).

## Results (`data/summary.csv`, `data/res/res_<TIC>.json`)
- 155 predicted windows in 23 stars; **23 measured, 132 unmeasured** (no or thin coverage). No window beat its upside-down limit.
- Stars with a usable test (1% dips recovered at least 3 in 4): TIC 164784457 (3 windows flat, 33/36 fakes back),
  TIC 312230566 (1 window, 30/31), TIC 366972961 (1, 24/27), TIC 396486931 (1, 22/27) and **Metronome**, TIC 55369219
  (2 windows, 38/39). Only 1% dips were testable; 0.3% dips came back in 0 of 26 to 39 tries in all five.
- 18 stars: unmeasured, either no window had coverage or the light curve is too noisy (for example Jitter, 13/38 fakes back,
  and TIC 27843942, TIC 427240420, TIC 387107961, 0 to 1 of about 38).
- **Carousel and Jitter, Metronome (their own orbits):** Carousel has 0 of 2 windows covered; Jitter 3 windows, too noisy;
  Metronome 2 windows flat. Geometry check (`sky_offset_Rsun_at_conjunction_A_B` in the res files): using the model's outer tilt,
  the third star would pass 62 to 108 solar radii (Metronome), 120 to 226 (Jitter) and 282 to 305 (Carousel) from the pair's
  centre on the sky, against stars of 1 to 2 solar radii. So no crossing is expected there, and a flat window agrees; this
  ignores the pair's own tilt and is a rough figure.

## Caveats
- The pair's eclipses are removed by folding; if their timing wobbles (large in these systems) the leftover can mimic or hide
  a dip. Null windows contain the same leftovers, so the cutoff is high in some stars (up to 8%: `limit_1e4` in the table).
- Fits of the outer orbit set the windows; a wrong orbit moves the crossing outside the window.
- TRICERATOPS not needed (nothing survived): unmeasured, not a pass. Nothing is a planet or a new object; nothing was
  submitted anywhere.

## Hunch
Hunch: none this run.

## Suggested test improvements
none. (Missing coverage and noisy light curves are data limits, not a gate weakness.)
