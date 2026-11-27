# Data sources: what the pipeline uses, and the plan for adding more

In plain words: the search looks for small regular dips in TESS light curves. Most dips that look like a planet are something else: two stars eclipsing each other, often a faint neighbour blended into the same TESS pixels, or a planet someone already found. Other surveys can catch those impostors, or confirm the star's size. This page lists what we already pull in, and the order in which we add the rest.

## The rule: a funnel, so new sources cost the search nothing

1. **Stage 1, every star:** the cheap TESS search only (light curve and the TIC row). No other archive is called.
2. **Stage 2, signals above the cutoff:** the cheap gates, including the known-planet lists (TOI, CTOI, SPOC TCE, at period ratios n/m up to 10).
3. **Stage 3, survivors only (a handful per run):** everything expensive, including every source on this page.

Each star is looked up once and cached in the shared data cache (`lccache`, [data-cache.md](data-cache.md)). Lists come down once a day or once a month, never once per star. Queries for many stars are batched, 500 ids per query. An archive error is recorded as *unmeasured*, never as a pass.

A new source goes in as **information only** first. It shows on the report and goes into the verdicts table, but it can't rule anything out. It becomes a real test only in a later PR with a new frozen calibration file, after it is scored on the settled-TOI answer key (planet loss of 2% or less on held-out stars) and on the never-get-worse scorecard.

## Audit (26 Nov 2026): what is already pulled in

| Source | What for | Where | Stage |
| --- | --- | --- | --- |
| TESS light curves: SPOC FFI, SPOC 2-min, QLP | the search itself | `lccache.lightcurve` | 1 |
| TESS pixel cutouts (TESScut) | which star actually dims (difference images) | `lccache.tesscut`, `transit/pixels.py` | 3 |
| TIC v8.2 (includes 2MASS J/H/K, Teff, radius, mass) | star size and density | `lccache.tic_info`, `transit/star.py` | 1-3 |
| Gaia DR3 `gaia_source`, full row (RUWE, image shape, RV, flags) | star distance and radius; the row is cached whole | `lccache.gaia_for_tic` | 3 |
| Gaia DR3 cone (all neighbours to G ~ 21) | which nearby stars could fake the dip | `lccache.gaia_cone`, `transit/pixels.py` | 3 |
| ExoFOP TOI and CTOI lists, all SPOC TCEs | don't re-find known signals | `lccache.toi_table`, `ctoi_table`, `tce_tables`, `transit/known.py` | 2 |
| AAVSO VSX variable stars | known variables nearby | `lccache.vsx_cone` (used by searches, not the toolkit) | by hand |
| Gaia DR3 eclipsing-binary neighbour, Gaia RV scatter | validated impostor tests (`vetting_gates_v1`) | `tools/vetting_gates.py` | scorecard and case scripts only, **not wired into the toolkit** |
| Gaia DR3 orbits (NSS), RUWE cuts, DSS/ZTF/DECam archives, SIMBAD | companion checks, old photos | one-off scripts in `cases/` and `searches/` | by hand |
| NASA Exoplanet Archive confirmed planets | | a copy in the Gaia DR4 thread's folder only | not used |
| Kepler / K2 light curves, Hipparcos, Pan-STARRS, LAMOST spectra | | | not used |

What this shows: the known-planet lists are already in (nothing to add there except planets that never became TOIs). Most Gaia information is already *downloaded* for every survivor but was only ever *read* by hand, one case at a time.

## The plan, cheapest and most useful first

Each step is one small PR. Steps that change how a signal is judged are testing-flow PRs and run the deep scorecard first (AGENTS.md).

| # | Source | What it catches | Cost | Status |
| --- | --- | --- | --- | --- |
| 1 | **Gaia DR3 flags for survivors**: RUWE, double-image signs, Gaia orbits (NSS) and accelerations, the target or a neighbour in Gaia's eclipsing-binary list, RV scatter, variability class | a hidden second star; a neighbour that eclipses | no new query for most stars (the row is cached); one small cached query each for orbits, classes and the eclipsing-binary cone | done (PR #57); info only (`calibration/gaia_flags_v1.yaml`) |
| 2 | **Confirmed planets** (NASA Exoplanet Archive `pscomppars`, daily) in the known-object check | planets from Kepler, K2 or radial-velocity surveys that never became TOIs | one list a day | done: on main with the T16 Planet Hunt list (PR #59, `known.EXTRA_LISTS`): 6,162 planets, 3,144 of their stars are not TOI hosts |
| 3 | **Gaia DR3 astrophysical parameters** (FLAME radius and mass, GSP-Spec temperature from Gaia's own spectra), then **LAMOST** spectra (northern sky) as a second opinion | a wrong star size, which makes a big object look planet-sized | one batched query per run | Gaia part done (PR #64, `star_params_v1`); LAMOST part done (PR #71, `lamost_v1`), info only |
| 4 | **Promote the validated Gaia tests** (eclipsing neighbour, RV scatter, orbit at the transit period) from info to kill tests | as step 1, but they can now rule a candidate out | none | done in this PR (`deep_tests_v4`, rule-out only: a warning rules out, missing data never holds back) |
| 5 | **Proper-motion anomaly**: Hipparcos vs Gaia (Kervella et al. 2022, one 118k-star table) for bright stars; Gaia DR2 vs DR3 for the rest | a heavy companion on a years-long orbit | one batched, cached look-up per survivor | Hipparcos part in this PR (`calibration/pma_v1.yaml`, info only); Gaia DR2-vs-DR3 part dropped (see below) |
| 6 | **Pan-STARRS catalog** (and 2MASS for the far south) for neighbours Gaia misses (very faint or red, or within ~1 arcsec) | a faint blended eclipsing binary | one cached cone per survivor | checked and not added: no difference between planets and false positives (`searches/ps1-neighbours-2026-11-27`) |
| 7 | **Kepler and K2 light curves** | an independent look at the same star, years earlier: a second set of dips, or a secondary eclipse | biggest: new light-curve reader, only a few % of TESS stars overlap | done in this PR (`kepler_v2`), info only |

Not planned: images (as opposed to catalogs) from Pan-STARRS or 2MASS. The pixel test already uses Gaia's positions, which are sharper than either survey's images. The old-photo check (DSS) already exists in a search folder and moves into the toolkit only if a case needs it.

## Step 1 in detail (PR #57)

`tools/transit/gaia_checks.py`, called from the deep stage (`pipeline.deep_periodic`, `deep_single`) for survivors only. It records these tests (names from `verdicts/tests.csv`), each with outcome `info` and a flag of *flagged*, *not flagged* or *not measured*:

- `gaia.ruwe`, `gaia.ipd_multi_peak`, `gaia.ipd_harmonic`: signs of a close double star. Cutoffs from the vetting study (`searches/vetting-tests-2026-11-26`). They lose 2-4% of real planets, which is too many to rule anything out.
- `gaia.companion`: Gaia found an orbit, an acceleration or an eclipse. The report says loudly when the orbit's period matches the transit period. This is how TOI-7761.01 was ruled out by hand (PR #22), and the new step finds it automatically.
- `gaia.eb_target`, `gaia.eb_neighbour`: the star itself, or a neighbour within 2 arcmin bright enough to make the dip, is in Gaia's eclipsing-binary list at the same period.
- `gaia.rv_epoch_scatter`: Gaia's speed measurements spread more than a planet can cause.
- `gaia.variability`: Gaia's variability class, when Gaia says the star varies.

New cache calls: `lccache.gaia_table(ids, table)` (batched, cached per star) and `lccache.gaia_eb_cone(ra, dec)`. Measured cost: a few seconds per survivor on a cold cache, nothing when cached.

## Step 3 (Gaia part) in detail (PR #64)

`tools/transit/star_params.py`, called from the deep stage right after the star is measured. One batched, cached look-up of Gaia DR3 `astrophysical_parameters` per survivor. Two information-only checks:

- `stellar.gaia_radius`: our radius (`transit/star.py`) vs Gaia's FLAME radius. Flagged when they are more than 3 sigma **and** more than 10% apart. FLAME uses the same Gaia brightness and distance as our method for hotter stars, so agreement is only a partial check; a disagreement is still worth a look. Gaia gives no FLAME radius for most red dwarfs, where our 2MASS-based radius is the better one anyway.
- `stellar.gaia_teff`: TIC temperature vs Gaia's (from its spectrometer when that measurement's quality flags are clean, else from its prisms). Flagged when they are more than 400 K apart.

Example: TOI-7555.01 (TIC 307036187, already ruled out as off-target) is flagged. Gaia's radius is 18% larger than ours, which fits its high RUWE: two stars blended together look like one bigger star.

## Step 3 (LAMOST part) in detail (PR #71)

`tools/transit/lamost.py`, called from the deep stage next to the Gaia second opinion. One cached cone look-up per survivor (`lccache.lamost_cone`, LAMOST DR5 AFGK parameters, VizieR V/164/stellar5, read through the Harvard VizieR mirror because the CDS server often resets connections). Three information-only checks:

- `stellar.lamost_teff`: TIC temperature vs the best LAMOST spectrum. Flagged when more than 400 K (or 3 sigma) apart.
- `stellar.lamost_logg`: surface gravity from our star's mass and radius vs LAMOST's. Low gravity means a bigger star than we think, which would make the "planet" bigger too. Flagged when more than 0.3 dex and 3 sigma apart.
- `stellar.lamost_rv`: with two or more spectra, how much the star's speed changed between nights. Flagged above 20 km/s (or 3 sigma): a sign of a companion star.

Limits: LAMOST sees only the northern sky (dec above about -10), so stars in the southern continuous viewing zone, where most of our searches so far ran, are always *not measured*. It also skips M dwarfs (they are in a separate LAMOST table without temperatures). Example: Kepler-10 (TIC 377780790) agrees on all three: 40 K, 0.16 dex, and two spectra 0.9 km/s apart.

## Step 4 in detail

`calibration/deep_tests_v4.yaml` adds `rule_out_tests`, applied by `pipeline.rule_out` in the deep stage. Derek chose
*rule-out only* (27 Nov 2026): a clear warning turns the check into a fail, which rules the candidate out; no
warning, or no Gaia data for the star, leaves it as information and changes nothing. Making the tests required, like
the pixel test, would have held almost every survivor back, because Gaia has speeds and orbits for only a minority
of stars.

- `gaia.eb_neighbour`, `gaia.rv_epoch_scatter`: the two tests validated in `searches/vetting-tests-2026-11-26`.
- `gaia.companion`: only when Gaia's orbit has the transit period **and** the companion is heavier than 13 Jupiter
  masses even at its lightest (`gaia_checks.companion_min_mass_mjup`, from the speed swing and our star mass), or
  the orbit is double-lined (the companion's own light is seen). Scored in `searches/gaia-ruleout-2026-11-27`:
  held-out half 0 of 670 planets lost, 28 of 719 false positives caught.

Everything else from step 1 stays information only.

## Step 7 in detail

`tools/transit/kepler.py`, called from the deep stage for survivors. `lccache.kepler_products(tic)` makes one cached
MAST query to see whether Kepler or K2 watched the star (official long-cadence light curves within one Kepler pixel).
`lccache.kepler_lc(tic)` downloads them only when they exist. Three information-only checks:

- `kepler.transit`: the dip at the TESS period (allowed to drift 0.2%) in the old data. Flagged when it should be easy
  to see but is missing, or is less than half TESS's depth by more than 3 sigma: a sign of a neighbour.
- `kepler.secondary`: a dip half an orbit later, S/N above 5 and at least 5% of the main dip.
- `kepler.odd_even`: odd and even dips more than 3 sigma and more than 10% apart.

On the 144 settled TOIs in the Kepler field (`searches/kepler-check-2026-11-27`), at least one check flags 9 of 100
real planets (most with known timing wobbles or a doubled TESS period) and 8 of 10 false positives. Version 1 of the
rules flagged 74 of the 100 planets and was replaced. Both versions are reported.

## Step 6: checked, not added

On 300 settled TOIs (150 planets, 150 false positives), Pan-STARRS sources with no Gaia match that are bright enough
to make the dip turn up about as often around real planets (29) as around false positives (25). Within 6 arcsec the
split is 15 vs 19, which is chance. Most of these sources are pieces of the bright target's own saturated image.
A test built on them would flag about 1 in 10 real planets for nothing, so it is not added. The cached look-up
`lccache.ps1_cone` stays for looking at a case by hand. Details: `searches/ps1-neighbours-2026-11-27/REPORT.md`.

## Step 5 in detail

`tools/transit/pma.py`, called from the deep stage with the Gaia flags. One batched, cached look-up per survivor (`lccache.kervella_pma`: Kervella et al. 2022, VizieR J/A+A/657/A7, through the Harvard mirror). One information-only check:

- `gaia.pm_anomaly`: did the star's motion across the sky change between Hipparcos (about 1991) and Gaia (2016)? Flagged when the change is more than 3 times its uncertainty, the catalogue's own binary cut. The report also gives how heavy a companion orbiting at 3 au would have to be.

Only stars Hipparcos measured (roughly V brighter than 11) are covered, so most TESS candidates come out *not measured*. Example: pi Mensae (TIC 261136679) is flagged (S/N 7.9, a companion of about 8 Jupiter masses at 3 au), which matches the known giant planet pi Men b on a 2,100-day orbit.

Dropped from the plan: a Gaia DR2-vs-DR3 motion comparison for fainter stars. The two releases overlap in time and have different reference frames, so the difference needs careful corrections (Brandt's catalogue does this only for Hipparcos stars). A home-made version would raise false alarms, so it is not built.
