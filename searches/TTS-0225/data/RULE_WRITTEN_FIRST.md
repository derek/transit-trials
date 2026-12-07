# Rule (copied from hunch H-0224 before any count; 7 Dec 2026 05:03 UTC)
For the 153 measured clean stars in ops/astrobot/dr4_scout/gaia_vs_tess/stars.csv: read Gaia DR4 G snapshots (ESA bulk files),
take snapshots within half of Gaia's duration of Gaia's own ephemeris (vari_planetary_transit), count separate dips (snapshots
more than 1 day apart). Compare the share of stars with 3 or fewer dips among stars that do not dip in TESS at Gaia's period
(dips_at_gaia_period False, 116) and those that do (37).
HELD UP IF the share with 3 or fewer dips is at least 1.5 times higher among the non-dippers AND the two 95% Wilson ranges do
not overlap. Stars whose snapshots cannot be read are unmeasured and left out of both groups (counted in the README).
Also reported, not deciding: the same comparison with Gaia's own num_in_transit column.
