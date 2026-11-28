# Process notes: aperture-gate calibration, 2026-11-26

New or changed process steps, for the guide.

- **Calibrate a pixel gate on TOIs with settled answers, both kinds.** Confirmed planets show the false-fail rate;
  false positives whose ExoFOP notes say "NEB" or "off target" show the real catch rate. Planted dips alone looked
  far better than the real catch rate (planted 1 px away: about 60% fail; real blends: 4 of 30).
- **A two-sided margin beats an error ceiling.** "Pass if clearly above the cut, fail if clearly below, otherwise not
  measured" keeps strong off-target signals as fails. A fixed ceiling on the error bar threw them away, because an
  off-target dip has little light in the small circle and so a large relative error.
- **Mask the real transits before measuring at transit-free phases.** For short periods the baseline window of a
  neighbouring phase otherwise contains the real dip (TOI-7766.01: phases 0.1 and 0.9 read -2 e/s).
- **Use robust scatter (MAD) over the transit-free phases**, and 14 phases instead of 8. One wild phase in eight set
  the whole error bar (TIC 402710280, phase 0.3).
- **Register images with the scene fit from `pixels.register`**, not a centroid on the target: a faint target next to
  a bright star slides onto the neighbour.
- **Widen the fitted Gaussian by 1.05** when planting dips. Measured on isolated stars' own images, with no transit
  information.
- **Say when a held-out set was seen before the rule was final.** It was here; the report says so.
- Merging with main: `pipeline.deep_periodic` now runs TRICERATOPS on survivors by calling `overall()`, so a new kill
  test that fails also skips TRICERATOPS automatically.
