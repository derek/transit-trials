# Expensive check X1: single-star fit to the DR4 XP spectrum vs infrared (red-excess test), written 3 Dec 2026 ~15:35Z

Approved in scope by the project lead ("Yes", 3 Dec 15:12Z, to all remaining expensive checks). Written BEFORE any lead's
X1 numbers were looked at. The prereg (giants/prereg_gp_v1.yaml expensive_after_gates) names "single-star fit to the DR4
XP spectrum (a hidden companion star shows as a red excess)" but gave no recipe; this file is that recipe.

## Idea
Gaia's GSP-Phot fits each XP spectrum with ONE star and predicts that star's absolute magnitude in 2MASS Ks
(absmag_ks_gspphot, gaiadr4.ap_xp). A faint companion star adds little light in the optical (where XP is) but more in the
infrared, so the observed Ks is brighter than the single-star prediction.

## Measurement
excess = absmag_ks_gspphot - (Ks_2MASS - 5 log10(100 / parallax_mas) - aks_gspphot)   [positive = infrared excess]
Ks from the 2MASS Point Source Catalogue (nearest within 2 arcsec after moving the DR4 J2017.5 position back to J2000 with
proper motion), Ks quality flag A or B, no contamination flag. Any missing input = unmeasured (never a pass).

## Calibration (the cutoff comes from stars that should pass, not from the leads)
Reference sample = the W6 control single stars (wobble/dr4_run/control_ids_w6v11.csv) with a measured excess.
sigma = 1.4826 x median absolute deviation of their excess; centre = their median.
Known answers must pass: the hosts of GJ 876 b, BD-17 63 b, HD 68638 A b, HD 91669 b, BD-00 4475 b, TYC 4998-437-1 b,
HIP 105707 b (those with a measured excess). If any fails, X1 is unmeasured for every lead.

## Rule
X1 fails if (excess - centre) > max(3 sigma, 0.10 mag). Otherwise pass. Fewer than 30 measured reference stars = unmeasured.
