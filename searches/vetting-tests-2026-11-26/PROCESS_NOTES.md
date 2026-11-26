# Process notes: vetting-test study (2026-11-26)

New or changed process steps, for the guide:

1. **Score a test on an answer key before trusting it.** Settled TOIs (TFOPWG CP/KP vs FP) are a ready-made answer
   key. Split by star (hash of the TIC), set cutoffs on one half with a planet-loss budget (here 2%), freeze them,
   score the other half once. Write the rules and adoption criteria down and hash them first (`prereg/`).
2. **Measure a test's cost in planets, not just its catch.** Our full gate set fails 55-57% of real TOI planets.
   The single-event gate (`G1_single`, max one-transit share < 0.3) fails every 3-transit signal by arithmetic;
   out-of-transit chi2 with white-noise errors and a flux-weighted centroid shift each fail 12-16%.
3. **Catalogue TOI ephemerides drift.** Refine P and epoch on a small grid before measuring anything at a
   catalogue ephemeris; otherwise later sectors show no dip and an on-target signal looks inconsistent.
4. **Gaia EB neighbour check (new gate).** Query Gaia DR3 `vari_eclipsing_binary` within 120" and match periods at
   ratios 1, 2, 1/2 within 0.5%, with a brightness check. Run a shuffled-period null to know the chance rate.
5. **Gaia RV scatter (new gate).** epoch scatter = radial_velocity_error x sqrt(2N/pi) for rv_method_used = 1;
   > 8.4 km/s fails. Most planet losses are cool M dwarfs near the RVS limit or hot fast rotators.
6. **CROWDSAP is not exact.** Per-sector depths of real, bright planets track (1-CROWDSAP)/CROWDSAP at high
   significance, so a depth-vs-crowding test needs per-sector crowding errors first.
7. **Tooling:** `lc.lightcurve(tic)` without `sectors=` calls the TESScut footprint look-up for every star (very
   slow for thousands); pass the TOI table's sector list, or read the local bundle. `lc.gaia_for_tic` was slowed
   to a crawl by the cache-size check walking the shared folder on each write; for thousands of stars, batch the
   DR2->DR3 match through `gaiadr3.dr2_neighbourhood` (145/150 identical ids in a cross-check).
   `lc.tce_tables(full=True).to_parquet` overflows; use pickle.
