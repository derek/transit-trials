# TOI-924 (TIC 382068562): eclipsing star pair with a curving eclipse schedule

**Status: lead.** Not a planet. A probable third star, not measured.

* **What it is.** TOI-924.01 was listed as a planet candidate (dips every 12.127 days, 1.9% deep). Gaia DR3
  measured the star swinging at 24 km/s on a 12.122-day orbit (source 4769649280577737728, spectroscopic
  orbit, eccentricity 0.33), the same period as the dips. The companion therefore weighs at least about
  0.29 solar masses: a star. A 2023 study using Gaia orbits (arXiv:2310.12380) already classed it as an
  eclipsing binary.
* **What we found.** In our transit-timing search ([search report](../../searches/ttv-search-2026-11-26/REPORT.md)),
  its eclipses run up to 9 minutes early and late along a curve over 2020-2025 (56 timed eclipses).
  Calibrated Δχ² 1,588 for a wobble against a cutoff of 430 (the largest from 1,634 fake transits);
  16× larger than any wobble fitted to the star's own fake eclipses.
* **Interpretation.** Light takes longer to reach us when the pair is on the far side of a third body.
  If that is the cause, the pair moves about 1.1 AU along our line of sight, needing a third star of at
  least about 0.4 solar masses. That number comes from one possible orbit.
* **Why only a lead.** Injecting the same wobble into the star's own fake eclipses returned its period in
  only 1 of 4 tries. The curve is real; its period and size are not measured.
* **Checks.** On target: the nearest Gaia star within 60" is 9 magnitudes fainter. Spacecraft clock: no
  sector-wide shift above 0.49 min. Timing shift vs eclipse depth: r = −0.02. Survives dropping any one
  sector. No timing study found (ADS full text, 26 Nov 2026; four TESS timing catalogues).
* **Next.** Gaia DR4 epoch data (December 2026); more TESS sectors; a secondary-eclipse timing.

Numbers: `../../searches/ttv-search-2026-11-26/data/scores_real.csv`, `ltte_check.json`, `numbers.md`.
