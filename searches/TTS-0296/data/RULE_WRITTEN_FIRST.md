# Rule written before any speed was fitted (9 Dec 2026, about 2:50 PM PT)

Only counts of stars and rows had been looked at. No fit, no swing, no mass.

Sample: every row of Gaia DR4 vari_planetary_transit (1,007 stars; list gaia_dr4_transit.csv, Heidelberg TAP, 6 Dec 2026).
Speeds: Gaia DR4 Spectroscopy/RvsEpochParametersSingle bulk files (ESA cdn), rows with rv_validity_flag true,
outlier_status 0, radial_velocity not null.

Per star, at each period tried (Gaia's own period; and the TESS period where TTS-0226's signals.csv has one):
fit a circular orbit v = g + a cos + b sin at that fixed period, with an extra-scatter term (grid profile), swing K = sqrt(a^2+b^2),
K_low = K - 1.96 sigma_K (0 if negative). Companion mass from K_low, the period, an edge-on orbit (sin i = 1) and the
primary's mass (Gaia DR3 FLAME mass where it has one, else 1.0 Sun with a flag, ESA TAP copy).

Verdict per star (best of the periods tried, the same rule for the scrambled copies):
- fewer than 10 valid speeds (or none): NOT MEASURED, never a pass.
- companion mass at K_low above 80 Jupiter masses: STAR (the dip is a star, not a planet).
- above 13 Jupiter masses: BROWN DWARF RANGE.
- else NOT RULED OUT (the speeds cannot exclude a planet; this is not a pass for the planet either).

Controls (both written now):
1. Scrambled speeds: 200 copies per star and period, speeds shuffled among the same times, same fit, same verdict rule.
   If the share of scrambled STAR calls is above 1% over the whole sample, the STAR calls are not trusted and the run says so.
2. Confirmed transiting planets (NASA pscomppars, matched by Gaia DR3 id, pl_bmassj under 13) that are on Gaia's list: they must
   NOT be called STAR. Any that are called STAR are reported with the number and looked at by hand.

Prediction: a minority (a fifth to a half) of the stars with at least 10 speeds is called STAR; stars with fewer than 10 speeds
are NOT MEASURED. A Gaia period that is a false rhythm (TTS-0224) can hide a real swing at the TESS period, so the TESS period is tried too.
