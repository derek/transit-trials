# Rule written before any Gaia-vs-TESS timing result (7 Dec 2026, 04:41 UTC)

Hunch H-0192 TEST, as written: fold TESS at ~3.0154 d, compare depth and duration with Gaia's table, and check Gaia's in-transit
passes against the 3.0154 d ephemeris. HELD UP IF Gaia's dip times fit that ephemeris.

Made concrete here, before looking at any Gaia epoch phases:
- "Gaia's in-transit passes" = the Gaia DR4 G epochs within half of Gaia's own duration (0.1706 d) of Gaia's own ephemeris
  (transit_reference_time 2769.9137 Gaia days, period 28.0899 d), from vari_planetary_transit. Expected: 12 (num_in_transit).
- TESS ephemeris = our own refit of P, T0 on the TESS curve, with its 1-sigma errors propagated back to the Gaia epochs.
- "Fit" = at least 10 of Gaia's in-transit passes (or at least 80% if the count is not 12) fall inside the TESS dip window
  (|phase| <= half the TESS duration + 3 x the propagated timing error). By chance alone the window catches ~5% of points.
- Second check (supporting, not deciding): the mean G-band drop of ALL Gaia epochs that the TESS ephemeris puts in transit
  agrees with the TESS depth within 3 sigma, and the epochs outside are flat.
- If the TESS ephemeris error at Gaia's epochs is larger than half the TESS period, the test is inconclusive.
