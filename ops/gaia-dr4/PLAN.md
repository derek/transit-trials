# Gaia DR4 searches: plan (written 2026-11-26, before release)

> **Release day: run things in the order in [dayone/DAY_ONE.md](dayone/DAY_ONE.md) (added 30 Nov 2026).** Setup and
> `mirror_probe.py` first, then Search 4 (black holes: minutes, `dayone/dayone_bh.py`), then Searches 2-3 (orbit
> tables) and 5-6 (wobble planets and brown dwarfs, `dayone/dayone_wobble.py`, added 30 Nov), then Search 1 (light curves: hours). Post every `ALERT` line to the project chat at once. ESA's release
> time is ~12:00 CET = 11:00 UTC; the scheduled start was moved to 11:10 UTC (3:10 AM Pacific). Nothing in the
> searches below changed.

Release: 2 Dec 2026. A scheduled check fires 2 Dec 11:10 UTC (3:10 AM PT; was 12:00 UTC until 30 Nov); if DR4 is not live,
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
*(30 Nov 2026: the planet and brown dwarf part is now frozen as Searches 5 and 6 below; their gates replace the
short gate list here.)*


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

## Search 4: black hole companions (added 2026-11-28, Derek; frozen before DR4)
Heavy, dark partners of ordinary stars, found from the same astrometric orbits as Search 2 but at the other end
of the mass range (dark mass > 3 Msun instead of < 80 MJ). Learned from Gaia BH1, BH2 and BH3 first. Frozen plan:
blackholes/prereg_bh_v1.yaml (hash in blackholes/HASHES.txt), gates scripts/bh_gates.py (self-test
scripts/test_bh_gates.py), plain-language write-up and public copy in the repo at docs/gaia_dr4_black_holes/.
Gates GB0-GB6: orbit precision, lower-bound mass function > 3 Msun, artefact checks (e <= 0.9, not 1 yr),
light budget against a hidden pair of stars, Gaia speeds match the wobble, our own from-scratch refit of DR4
epoch astrometry with a time-shuffled null, no blending neighbour. NO RUWE cut (BH1-3 have RUWE 3.4-9.2).
Recovery test: BH1, BH2, BH3 must pass; 5 known impostors must fail. DR3 rehearsal: 7/7 right, and only
BH1 + BH2 of 1,902 heavy DR3 orbits pass. Shares Search 2's download (one query, two mass ranges); the
1-3 Msun "mass gap / neutron star" list is information only. TESS ellipsoidal (egg-shaped star, no eclipse)
is a separate, noisier route and is NOT part of this search.

## Searches 5 and 6: giant planets and brown dwarfs by wobble (added 2026-11-30, Derek; frozen before DR4)
These make Search 2 concrete and frozen. Same orbit table as Search 4, other end: every orbit whose hidden partner could
weigh under 80 Jupiter masses (fM < 0.02 Msun, cut at the archive; one download for both). The companion's true mass
comes from the ellipse size, the period and the star's mass (FLAME, else an absolute-G table).
- **Search 5, giant planets** (under 13 Jupiter masses), plan `giants/prereg_gp_v1.yaml`. Gaia is most sensitive to
  giant planets on 1-5 year orbits around nearby small stars, especially M dwarfs. Extra step: for every survivor whose
  orbit could be edge-on, predict when the planet would cross the star and look for a dip in TESS at exactly those
  times (`scripts/wobble_transits.py`; a label, never a gate). A dip at a time fixed by Gaia alone would be a strong,
  falsifiable result.
- **Search 6, brown dwarfs** (13-80 Jupiter masses), plan `browndwarfs/prereg_bd_v1.yaml`. Close-in brown dwarfs are
  rare (the "brown dwarf desert"), radial-velocity surveys give only minimum masses, and many past "brown dwarfs"
  turned out to be small stars seen face-on. Gaia gives the true mass, and Gaia's own speeds already check it.
Gates W0-W6 (`scripts/wobble_gates.py`, self-test `scripts/test_wobble_gates.py`): orbit significance and parallax;
mass in range and measured to 25%; artefacts (e <= 0.9, not within 2% of a year, 10 d to the DR4 span); no hidden
second star (not over-bright for its colour against `wobble/ms_locus_dr3_50pc.csv`, no double-lined solution); Gaia
speeds no bigger than the companion allows; no blending neighbour; our own from-scratch refit of DR4 epoch astrometry
with the Search 4 fitter unchanged (`scripts/wobble_refit.py`, self-test `wobble/w6_selftest.json`), against 200
time-shuffled copies and with each year left out. Null run: 100 single stars with no Gaia orbit through the same refit.
Recovery test (`wobble/known_answers_v1.yaml`): 2 known planets and 7 known brown dwarfs must be kept; 8 companions
shown to be stars must not become candidates. DR3 rehearsal (`wobble_dr3_rehearsal/`): see the plans'
`dr3_rehearsal_result`. Runner `dayone/dayone_wobble.py`; run order in `dayone/DAY_ONE.md` section 2b (after Search 4).
Not part of these searches: planets around white dwarfs and Gaia-photometry single dips (ideas offered on 29 Nov, not
planned).

## Search 7: wide-binary gravity test, Newton vs MOND (added 2026-11-30, Derek; plan frozen before DR4)
Do pairs of stars thousands of au apart orbit as Newton predicts, or about 20% faster (pull 1.4-1.6x Newton) as
MOND predicts near the Sun? Statistical 2D test on pairs within 130-300 pc. Frozen plan:
widebinaries/prereg_wb_v1.yaml (hash in widebinaries/HASHES.txt; public copy docs/gaia_dr4_wide_binaries/ in the
repo). Measured number gamma = pull / Newton in bins of Newtonian acceleration; dividing line 1.20. All 120 variants
(both published camps' choices: hidden-star fraction calibrated on close pairs or free, purity ladder P0-P4, distance,
orbit shapes, masses) are reported with their spread. DR4 velocities stay blinded (secret factor k, sealed seed in
widebinaries/sealed/) until code + DR3-tuned settings are hashed. Known answers: fake Newton/MOND catalogues, close
pairs = Newton, DR3 rehearsal reproduces both Banik+2024 and Chae 2023. NOT a day-one run: no DR4 wide-binary query
until the code is built and rehearsed on DR3. Scoping doc: https://claude.ai/artifact/RJHxzs1ZbHkyf6R3fKreHu.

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
- (added 2026-11-28, Gaia focus A3) FIRST run `python3 scripts/mirror_probe.py`: writes mirror_status.json
  with which servers carry DR4 and the order to use (source tables: ARI, ESA, AIP, VizieR; light curves:
  ESA DataLink, ESA CDN bulk, AIP). Test names for GA0-GA8 and N6 are in verdicts/tests.csv (group
  gaia_lc; gaia_gates.GATE_TESTS maps gate labels to them; missing-input gate = 'unmeasured' row).
  Find DR4 ids via gaiadr4.dr3_neighbourhood (probable_match), NEVER by reusing the DR3 number; see
  docs/gaia_dr4_release_day.md in the repo. Use lc.gaia_dr4_for_tic(tic) (merged 29 Nov, PR #164;
  also in shared-data/lccache.py); record ambiguous matches as gaia.dr4_id_match unmeasured.
