# TTS-0274: Do known giants' transits change slowly? (Q-0019, first slice)

**Result: no candidate. Of the 40 brightest known giant-planet candidates with 8 or more TESS sectors, 16 had enough years of data to measure. None shows a steady change in how long its dips last (largest 1.7 sigma). Four show a steady change in dip depth above 3 sigma, but the depth changes by only 1% to 15% a year while the duration stays the same, which is how changing contamination or background correction looks. They are unvetted leads at most. 24 stars could not be measured and are unmeasured.**

## Idea and prediction (written before the run)
A hot or warm Jupiter with a hidden companion can slowly tilt its orbit, which would make its dips longer or shorter, or
shallower, from one year to the next (inspired by TOI-2535 b, arXiv 2611.13343). **Prediction:** about 1 star in 40 shows a
duration or depth trend above 3 sigma that survives the controls; stars with fewer than 3 usable years are *unmeasured*.
This is a new kind of search (RUNBOOK section 1c), so the method was checked first (below).

## What was done (`scripts/trend.py`)
1. **Sample.** ExoFOP TOI list of 8 Dec 2026 (`/mnt/project-files/shared-data/lists/exofop_toi/2026-12-08.csv`): planet radius
   over 8 Earth radii, period under 30 days, 8+ sectors, not a false positive; the 40 brightest by TESS magnitude (`data/sample.csv`,
   Tmag 7.8-10.6). Fresh-scorecard stars were not looked at. The pre-filter was not run: these are known TOIs on purpose.
2. **Light curves.** TESS-SPOC 2-minute data through `hunt_kit.load` (all 40 had one), good-quality cadences, per-sector
   running-median detrend with the transits masked.
3. **Fit.** One global trapezoid fit (time, period, depth, duration, ingress) then a fit per calendar year of TESS data
   (depth, duration, mid-time offset; ingress ratio fixed). A year counts only with 3+ transits that are mostly covered.
   The trend is a straight line through the yearly values, with its error inflated when the scatter between years is
   larger than the fit errors. At least 3 years are needed.
4. **Control made for the signal.** Real transit removed, a constant-shape transit of the star's own depth and duration
   planted at three other phases, run through identical steps: 48 trials on the 16 measured stars (`data/results.json`, key `null`).
5. **Known answer.** Same planting with the duration growing 10% a year: 45 of 48 recovered above 3 sigma (94%, 95% range 83-98%;
   median 19 sigma).
   Not run on a published trend (none to hand), so the known answer is a planted one only.
6. Time: 1.5 minutes of fitting, about 35 minutes in all. DIPLO 0.17.2 (newest official release, commit `a58856ff`); only
   its light-curve loader was used, no gate.

## Results (`data/results.json`, `data/run.log`)
- Measured: **16 of 40** (3 or 4 usable years). Unmeasured: **24** (only 1 or 2 years with 3+ covered transits, for example TOI-4505 has 33 sectors but only 2 usable years).
- Duration trend: largest is 1.7 sigma (TOI-1425.01, TOI-1364.01); **0 of 16 above 3 sigma**. The control gives 2 of 48 above 3 sigma (4%, 95% range 1-14%), so 3 sigma
  alone is a loose cutoff here; with so few years, the control's 95th percentile is 2.6 sigma.
- Depth trend: 4 of 16 above 3 sigma (control: 3 of 48, 6%, 95% range 2-17%; expected about 1 of 16). TIC 230088370 (TOI-1176.01, depth
  5,600 to 4,800 ppm), TIC 277447970 (TOI-1361.01, 4,700 to 5,200), TIC 196201652 (TOI-7179.01, 730 to 1,010) and TIC 387259626
  (TOI-1455.01, 16,200 to 15,800). Durations of these stayed the same within 0.05 hours (TOI-7179.01: 3.55 to 4.08 hours, 1.5 sigma).
  The quoted sigmas assume the yearly errors, and the big ones (12.6 for TOI-1176) are not trusted. Not checked on a pixel level, with another
  aperture or against the crowding correction, so these are unvetted leads and likely instrumental. Not new planets or new physics.

The prediction (about 1 star in 40) is met only in the weak sense: no duration trend, 4 depth leads, which the control says is roughly 1 expected by chance.

## Hunch
Hunch, not a finding: depth trends with a constant duration probably come from each sector's background and crowding correction,
not from the planet. A 2-pixel versus 1-pixel aperture comparison on the four stars would test it (`data/results.json`).

## Unmeasured
24 of 40 stars (too few years); stars with fewer than 8 sectors; QLP and full-frame data not used (would add years). TRICERATOPS not run: no star survived as a candidate.

## Suggested test improvements
None.
