# Deviations from the pre-registered plan (logged as they happen)

1. **2026-11-26 ~07:00 UTC (written just before 03_thresholds.yaml was frozen at 07:03), before any new-test threshold was set or any holdout number was looked at.**
   Looking at the DEV half only, the pre-registered combined established set (A) fails 413 of 724 dev planets (57%).
   Four tests cause most of it: single-event domination (E_single, 175 planets; it fails *every* signal with exactly
   3 transits, since each then carries 1/3 > 0.3 of the signal), out-of-transit chi2 with white-noise errors (E_oot, 112),
   our FFI flux-weighted centroid shift (E_centroid, 86; real on-target transits of bright stars move the centroid
   whenever neighbours share the aperture) and the central/edge depth V-shape ratio (E_vshape, 66).
   Baseline A therefore leaves almost no planets to lose and few false positives to find.
   **Added (post hoc, clearly labelled):** baseline B = A without those four tests (each loses > 9% of dev planets).
   Adoption criteria (b)-(d) are evaluated against both A and B; the paper reports both and says B was added after
   seeing dev results. Thresholds of the new tests are not affected (they are set on dev planets only).
