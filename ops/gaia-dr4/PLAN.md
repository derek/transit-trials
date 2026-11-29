# Gaia DR4 searches: plan (written 2026-11-26, before release)

Release: 2 Dec 2026. A scheduled check fires 2 Dec 12:00 UTC (4 AM PT); if DR4 is not live,
it retries every 6 h up to 3 times, then tells Derek.

## Search 1: transits and eclipses in DR4 light curves

**What Gaia can and cannot do (from tests on DR3, see PROCESS_NOTES.md).** Gaia takes a
~40-second snapshot of each star roughly 80 times over 5.5 years (DR4). A transit is only
caught if a few snapshots happen to land in dips. Even for real hot Jupiters on bright stars,
DR3's ~50 snapshots usually pointed at the wrong period. So Gaia is used as a dip finder, and
the period is pinned down with TESS (whole sky, to about G 16) or ZTF (north of Dec -30,
to G ~20).

**What the fake-transit tests showed (data/inject_v1.csv, 30 per setting, so +-10%):**
with DR4-like sampling, a 1-3% deep transit on a Sun-like star is detected about a third of
the time and its true period is among the top 10 Gaia periods in about 30%; with DR3
sampling about a quarter / a fifth. A 0.3% dip is almost never found. Short transits on M
dwarfs (about 1 hour) are mostly missed even in DR4, because only 1-2 snapshots land inside.

**Where new finds are most likely (revised after the tests):**
1. Hot Jupiters and brown dwarfs on faint Sun-like and K stars (G 13.5-16.5). Older ground
   surveys stop near G 13, and TESS alone is noisy there, but TESS still has data. Our edge:
   combine Gaia's few deep points with the TESS light curve of the same star, which pins the
   period. Gaia's own pipeline uses Gaia data only, so this joint search should find things it
   missed or could not confirm.
2. Eclipsing binaries with M dwarfs and brown dwarfs (deep, often longer eclipses): catalogued
   on a separate track.
3. Giant planets on M dwarfs: still searched (deep, so visible if 3+ snapshots land), but
   expected yield is low.
White-dwarf transits last minutes and Gaia would almost never catch them: not searched.

**Target tiers (run in order, stop when download time runs out):**
1. FGK dwarfs G 13.5-16.5 within ~1 kpc with TESS FFI light curves (QLP / TESS-SPOC / TESScut).
2. M dwarfs within 200 pc, G 13-18.5 (EB / brown dwarf / giant planet track).
3. Everything else in DR4's own eclipsing-binary list near our earlier TESS fields, for
   cross-checks.
Light curves via DataLink in batches through the shared cache (lccache.cached_url); per-CCD
data only for survivors of the cheap gates (GA4 needs it).

**Steps:** search (scripts/gaiats.py) -> null run on flipped light curves of the same stars
sets the SNR cutoff -> gates GA0-GA7 (scripts/gaia_gates.py, self-tested) -> GA8: TESS FFI /
ZTF light curve at the Gaia-allowed periods -> expensive battery (pixel-level checks, archival
images, literature/ADS) as in the TESS runs.

**Known-answer checks on release day:** DR3's 181 TESS-confirmed hot Jupiters and DR4's own
1,007 transit candidates must be recovered at the expected rate (from injection tests) before
any new candidate is believed.

## Search 2: wobble planets and brown dwarfs (astrometric orbits)

Gaia sees some stars move in a small ellipse because an unseen companion tugs on them. From
the ellipse size, the period and the star's mass we get the companion's mass
(scripts/wobble.py). Tested on DR3: 11 known RV planets / brown dwarfs come back at the right
period with masses within ~0-40% of the published ones (HR 810 b 6.3 vs 6.2 MJ, HIP 66074 b,
Gaia-4b, Gaia-5b, GJ 876 b, ...).

On DR4: take all orbit solutions with companion mass < 80 Jupiter masses ->
gates (significant orbit, mass error < 20%, period not near 1 yr or other known Gaia artefact
periods, not in DPAC's own exoplanet list or known planet catalogues) -> TESS cross-match:
(a) TOI hosts with a newly measured wobble companion; (b) nearly edge-on orbits
(inclination 80-100 deg): predict when the companion would pass in front and look for a single
transit in TESS at that time. A transit at the predicted time would be a strong, falsifiable
result.

## Search 3: hidden companions of our own stars
Predictions for the 4 triple candidates and 2 new eclipsing binaries are written down in
companion_predictions.md before DR4 exists, so DR4 can confirm or refute them.

## Process rules carried over
Cheap gates first; every gate made to fail once on purpose; empty input or timeout is never
a pass ("unmeasured"); null/noise baselines recomputed per run; TESS/VSX/literature
cross-match early; numbers re-derived from raw output; cases added to derek/transit-trial at
the end (pull first).

## Release-day checklist (added 2026-11-26)
- Before testing any star: check the shared verdicts table (shared-data/verdicts, `vd.checked`, `vd.explain`).
- Record every DR4 result there via `vd.Run(sample='gaia-dr4-...', threshold_version='GA-gates-v1')`;
  add the GA*/GA3b gate names to verdicts/tests.csv first. Null runs: data_kind='inverted';
  injections: 'injected'. Outages (incl. SkyBoT, DataLink) = 'unmeasured'.
- Bulk DR4 light curves on local session disk only (project storage is capped); results and
  small inputs to discovery-gaia-dr4/. Other downloads through lccache.
