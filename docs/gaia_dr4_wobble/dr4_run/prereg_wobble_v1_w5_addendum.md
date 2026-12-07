# Addendum: W5 v1.1 (neighbour check), 3 Dec 2026

Approved by the project lead on 3 Dec 2026 at 05:09 UTC (decision card in the Gaia DR4 search thread). Applied before any rerun.

motivated_by: the Searches 5-6 DR4 recovery test FAILED on 3 Dec ~04:30Z. Must-keep brown dwarf HD 68638 A b
(DR4 1035000055055287680, G 7.3, 35 MJ, P 240 d) came out Ruled out at W5 ("no Gaia source within 2 arcsec brighter
than G+4"). Its 2" cone in gaiadr4.all_source_astrometry holds 29 other sources, 5 of them brighter than G 11.3,
and NONE of those 5 is in the main Gaia catalogue (in_gaia_source = False; spurious_class 0 or 16; quality_flag 5/21).
DR3 cones used gaiadr3.gaia_source, which only holds catalogue sources; DR4's all_source tables also carry
non-catalogue detections around bright stars. This is data-model drift, not a property of the star.

Scale: of 306 shortlisted stars that failed W5, 179 fail only because of non-catalogue sources; 127 have a real
catalogue neighbour (file wobble/dr4_run/w5_fail_diag.csv).

## Change (the only one)
W5 counts only neighbours with in_gaia_source = True (the DR4 equivalent of DR3's gaia_source). Radius (2"),
brightness limit (G+4), ipd_frac_multi_peak cut and "unmeasured never passes" are unchanged.

## Acceptance (decided before rerunning)
1. Recovery test passes in full (all must-keep with a DR4 orbit kept, no must-not at Weak or better).
2. Report how many W5 results change, both directions.
3. If 1 fails, Searches 5-6 stay stopped; nothing else is changed.
Search 4 (GB6, same cone code) is re-checked under the same rule for the record; its tiers do not change without a look.
