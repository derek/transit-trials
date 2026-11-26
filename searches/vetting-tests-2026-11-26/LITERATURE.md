# Literature check: which vetting tests already exist (2026-11-26)

Searched NASA ADS (API) and read the test lists in the Kepler Robovetter (Thompson et al. 2018, 2018ApJS..235...38T,
appendix A), LEO-Vetter (Kunimoto et al. 2025, 2025AJ....170..280K), the TOI catalogue paper (Guerrero et al. 2021,
2021ApJS..254...39G) and ExoMiner++ (Valizadegan et al. 2025, 2025AJ....170..287V). The point: don't claim an old test as new.

## Already established (we must NOT call these new)
| Test | Where it comes from |
|---|---|
| SNR, model fit, transit-likeness (LPP), sine-wave check (SWEET) | Kepler Robovetter; LEO-Vetter §3.1-3.3 |
| Per-transit checks: single-event domination, depth mean-to-median (DMM), per-transit SNR consistency, Chases, Rubble, Marshall, Zuma | Robovetter A.3.5-A.3.7; LEO-Vetter §3.6-3.12 |
| Uniqueness / model-shift (is the dip unique in the fold?) | Coughlin et al. (Robovetter A.3.4), LEO-Vetter §3.9 |
| Odd/even depth, secondary eclipse (any phase), albedo test, V-shape, out-of-eclipse variability, size | Robovetter A.4; LEO-Vetter §4.1-4.4 |
| Centroid offset, difference images, ghost (core/halo aperture) diagnostic | Bryson et al. 2013; Twicken et al. 2018 (DV); Robovetter A.5; LEO-Vetter §4.5; SPOC DV |
| Ephemeris matching to other stars' signals | Coughlin et al. 2014 (2014AJ....147..119C); Robovetter A.6 |
| Planet-in-star, stellar density from the transit ("asterodensity") | Robovetter A.7.1; Kipping 2014 (2014MNRAS.440.2164K); Sliski & Kipping 2014 |
| **Seasonal depth differences** (depth changes between Kepler seasons because the aperture changes) | Robovetter A.7.2: *informational only, never used to fail a signal* |
| **Depth vs aperture size** (QLP's five apertures; depth growing with aperture = signal from a neighbour) | Guerrero et al. 2021; Kunimoto et al. 2022 faint-star search; done by eye by the TOI team ("depth-aperture correlation" in ExoFOP comments) |
| Ellipsoidal/beaming/reflection (BEER) to find or weigh companions | Faigler & Mazeh 2011 (2011MNRAS.415.3921F); ExoMiner++ uses phase-folded trend data to spot SEB1 ellipsoidal variation |
| Gaia RUWE as a sign of an unresolved companion | Belokurov et al. 2020 (2020MNRAS.496.1922B); Ziegler et al. 2020 for TOIs |
| Gaia RV variability (radial_velocity_error, rv_chisq_pvalue, rv_renormalised_gof) | Katz et al. 2023 (2023A&A...674A...5K); TFOP members quote it informally in ExoFOP comments ("Gaia DR3 RV error ~1.9 km/s") |
| Bayesian false-positive probability from the star field | vespa (Morton 2016), TRICERATOPS (Giacalone et al. 2021) |
| Machine-learning vetters | Astronet (Shallue & Vanderburg 2018; Yu et al. 2019), ExoMiner/ExoMiner++ (Valizadegan 2022, 2025), DAVE (Kostov et al. 2019), Triple-9 (Cacciapuoti 2022), RAVEN (2026), WATSON-Net (2025) |

## What we could not find in the literature (searched ADS full text, 26 Nov 2026)
1. **A crowding-model fit of per-sector depths.** Kepler had seasonal depth differences, informational only; TESS vetting
   uses depth vs aperture size by eye. We found no published test that fits each sector's corrected depth against that
   sector's crowding value (`CROWDSAP`) and asks which source model fits: "same depth every sector" (on target) or
   "depth proportional to (1-CROWDSAP)/CROWDSAP" (light from a neighbour, mis-corrected). This uses only the light-curve
   file headers, so it costs nothing extra. *Closest prior work: Robovetter A.7.2 and the QLP depth-aperture check.*
2. **Matching a TOI's period against Gaia DR3's 2.2 million eclipsing-binary candidates (Mowlavi et al. 2023) among
   neighbours within 2 arcmin.** Gaia separates stars TESS blends. Ephemeris matching (Coughlin 2014) used Kepler
   and TESS's own signals; ADS full-text search found Gaia EB cross-matches only in individual-system papers
   (e.g. GJ 774, 2026arXiv261028575T), not as a systematic vetting test.
3. **Scoring Gaia RV-variability and Gaia duplicity indicators as pass/fail vetting gates against settled TOIs.** These
   are known indicators; what's new is measuring how well each works as a gate on the TOI answer key.
4. **Ellipsoidal mass ceiling across the whole TOI list**, i.e. turning the egg-shape amplitude into a companion
   mass and failing signals whose companion must be a star. The physics is old (BEER); its use as a gate scored on
   settled TOIs is what we test.
5. **Gaia DR4 in-transit epoch test (pre-registered only).** Gaia resolves neighbours 0.4" apart. Its epochs that
   fall inside a TESS transit window should show the dip if the target is the source. DR3 published epoch
   photometry only for variables, so this can be tested properly only after DR4 (expected December 2026).

So: items 1-2 are new as tests (to the best of our search); 3-4 are known indicators newly scored as gates; 5 is a
pre-registration. The paper must say this plainly.
