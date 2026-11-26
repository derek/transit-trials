# TOI-1425 (TIC 350132371, BD+68 1260): eclipsing star pair whose eclipses move together

**Status: lead.** Not a planet. A probable third star, not measured.

* **What it is.** TOI-1425.01 (dips every 1.032 days, 0.5% deep) is rated ambiguous by TESS follow-up
  (significant odd/even differences) and is listed as an eclipsing binary in a 2026 study of flares in
  eclipsing binaries.
* **What we found.** In our transit-timing search ([search report](../../searches/ttv-search-2026-11-26/REPORT.md)),
  207 eclipses were timed over 2019-2025. They run up to 5 minutes early and late in a slow pattern.
  Calibrated Δχ² 1,992 for a wobble against a cutoff of 430; 13× larger than any wobble fitted to the
  star's own fake eclipses.
* **Both kinds of eclipse move together.** Split into odd and even eclipses, both shift by the same amount
  each season (for example −5.1 and −3.1 minutes in one season, +2.8 and +4.5 in another). A slowly turning
  orbit would move them in opposite directions; a third star moves them together.
* **Independent hint.** Gaia DR3 sees the star's position wobbling far more than for a single star
  (RUWE 19.3) and its radial velocity spread by 9.4 km/s, both signs of an extra body. Gaia gives no orbit.
* **Interpretation and caveat.** As light-travel time, the pair moves about 0.6 AU along our line of
  sight, needing a third star of at least about 0.3 solar masses (one possible orbit). Injecting the
  same wobble into the star's own fakes returned its period in only 1 of 4 tries, so the orbit is not
  measured.
* **Checks.** On target: the nearest Gaia star within 60" is 7.7 magnitudes fainter, too faint to make
  these dips. Timing shift vs eclipse depth: r = −0.18. Survives dropping any one sector. No timing study
  found (ADS full text, 26 Nov 2026).
* **Next.** Gaia DR4 (December 2026) should show the astrometric orbit if the third star is real.

Numbers: `../../searches/ttv-search-2026-11-26/data/scores_real.csv`, `ltte_check.json`, `numbers.md`.
