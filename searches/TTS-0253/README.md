# TTS-0253: Is any Gaia DR4 black-hole orbit really a black-hole pair?

**Result: no signal, and honestly almost no sensitivity.** Of 26 Gaia DR4 dark-companion orbits that our own fit reproduced, none shows the orbit twisting that an inner black-hole pair would cause (smallest chance probability 0.02, 2 of 26 under 0.05 where about 1.3 are expected by luck; BH25 and BH6, both Unconfirmed at best and not claimed). The injection check shows why: at the stars' real distances, today's Gaia data could see a pair only in rare, tight, heavy, tilted setups.

## What was asked
Derek picked option 1 of the coordinator's list: a star circling an invisible mass that could itself be two black holes. An inner pair would (a) slowly turn the star's orbit (precession) and (b) leave ripples. Ripples at the inner period are far below Gaia's precision (suppressed by (P_in/P_out)^2), so the test is the turning, which shows up as the orbit's shape constants drifting during the 5.5 years of data.

## Method
1. **Sample**: Gaia team's own BhTwoBodyOrbit list (126 rows; ESA bulk Parquet, `Performance_verification/BhTwoBodyOrbit`), confidence 1-2 and period >= 300 d: 38 stars. Epoch astrometry (ESA bulk `EpochAstrometryGoldenSample`, TAP not needed) exists for 30; 8 have none in the bulk files = **not measured**.
2. **Fit from scratch** (`ops/gaia-dr4/scripts/bh_gb5.py`), errors rescaled so a good fit has chi2/dof 1 (never shrunk). A fit counts only if it reproduces Gaia's period (10%) and a0 (15%): 26 of 30 do; 4 do not (**not measured**: 1375023957225438976, 1825519537883374080, 2069473267946643200, 5523827331394385536).
3. **Pair test**: refit letting the orbit constants drift linearly (4 extra numbers). Control: 100 simulated pure single-companion orbits per star, residuals shuffled among epochs, same two fits; p = share of controls with a drift gain at least as big.
4. **Injection**: 3-body integration (star + two black holes, DOP853), projected onto the real scan times of two real stars, best plain orbit removed, leftover chi2 reported (grid_results.json: 128 setups x 3 sky angles; 64 are stable by the Mardling-Aarseth rule).

## Numbers
- Real stars: `data/real_results_flagged.json` (per star: fit, drift gain, p). 26 reproduced; p range 0.02-0.91; 2 below 0.05 (BH25 p 0.020, BH6 p 0.050), expected 1.3 by chance; best-of-26 corrected p about 0.5.
- Controls' largest drift gain per star: 9-33; real maxima: 10.3 (an unreproduced orbit), 9.5 (BH25).
- Injection (distance 1 kpc, bright star, chi2 left over after the best plain orbit): outer period 700-1300 d, inner pair 15x shorter: 1-63 depending on total mass (10 or 25 Suns), pair tilt (0 or 60 degrees); at 40x shorter: under 6. For a faint star (G 15.6) everything is under 5. Signal scales with parallax squared, and these stars sit at 0.3-1.5 mas (0.7-3 kpc) so the real numbers are 2-10x smaller. Needed to pass the control: about 25-30. So a pair could be seen only around a bright, near star with a heavy, tight, tilted pair.

## Prior art
- Gaia BH1 was checked for an inner binary with ESPRESSO and none was found ([arXiv 2312.05313](https://arxiv.org/abs/2312.05313)); an earlier proposal to find triples in astrometric orbits: [arXiv 1905.08542](https://arxiv.org/abs/1905.08542). No published precession search over the DR4 dark-companion list was found (web search 8 Dec 2026, not exhaustive).

## Second star beside the dark companion's star? (added 8 Dec, Derek's follow-up question)
Question: could a heavy "dark" companion be a hidden multiple-star system, or does a black hole have two stars (a triple)? Method (`scripts/s04_neighbours.py`, ESA TAP DR4 `gaia_source`, all 38 stars): neighbours within 60 arcsec with parallax within 3 sigma and a tangential speed difference below the escape limit for a 20-Sun system; control = same cuts around 6 empty offset positions 1-2 degrees away.
- Result: 27 matches around the real stars (12 stars with at least one) vs about 6 expected from the controls (about 4 stars). Most of the excess is faint (G 19-21) stars whose big errors let them pass, in crowded fields, plus two real ones below.
- **Cautions, not finds**: Gaia 4104288482014341760 (conf 2, P 547 d) has a G 14.6 neighbour 4.8" away at parallax 0.462 vs 0.454; 5523827331394385536 (conf 2) has a G 10.5 neighbour 1.9" away at 0.403 vs 0.366, and its fit already failed to reproduce Gaia's orbit (blend likely). Neither is one of the Gaia team's confidence-1 black holes. None of the 20 confidence-1 stars has a believable co-moving companion. Data: `data/neighbours.json`.
- Not tested: a second star closer than ~1.5" (blended), Gaia RV-trend and acceleration terms.

## Follow-ups (8 Dec, Derek: "1, 3")
**Bigger control for the two near-chance stars** (1,000 shuffles each, `data/real_results_1000.json`): Gaia-BH25 p = 0.022 (drift gain 9.5; largest control 15.0), Gaia-BH6 p = 0.067 (8.7; largest control 20.7). With 26 stars tested, a p of 0.022 is expected by chance (best-of-26 corrected p about 0.4). Both stay "no signal".

**Gaia DR4 radial velocities** (`scripts/s05_fetch_rv.py`, `s06_rv.py`; ESA bulk `RvsEpochParametersSingle`; `data/rv_results.csv`): 20 of 38 stars have at least 8 valid epochs; 18 do not (no or too few valid speeds) = **not measured**. Orbit shape from Gaia's period and eccentricity, time of periastron scanned, size and angle free; then a linear trend in the leftovers with a 2,000-shuffle control.
- 13 stars fit the single dark companion cleanly (reduced chi2 0.3-2.6), including 5 of the Gaia team's confidence-1 black holes (BH2, BH3, BH12, BH15, BH26; reduced chi2 0.8-1.5). **None of the 13 shows a trend** (smallest p 0.10 across them all; 0 under 0.05). Recovered amplitudes match known values (BH2 25 km/s, BH3 57 km/s), so the method works.
- 7 confidence-2 stars do **not** fit one dark companion: reduced chi2 7 to 897 (Gaia 2008025716301531392, 2013448099637948672, 4060423843624457728, 4104288482014341760, 5241913370370766848, 5334418414698679936, 5865791558052015872). Five of the seven are bright (G under 12.5), which suggests a star that is itself variable or a visible companion rather than a black-hole pair; 4104288482014341760 is also the one with the G 14.6 neighbour 4.8" away. Caution only: these were already the weaker half of Gaia's list. Not pursued.
- Also looked up `nss_multiple_orbits`, `nss_acceleration_astro` and `nss_non_linear_spectro` on ESA TAP for the 38 stars: no rows (nothing to cross-check there).

## Not done / next
Tests used linear drift only; the 8 stars without epoch data and 4 unreproduced fits are unmeasured; set of stars is confidence 1-2 (1-3 Msun floors for conf 3 not read). Confidence-3 rows and the 8 stars without epoch data are untested.

## Suggested test improvements
None for DIPLO (this is Gaia-side). Hunch for later: DR4 radial velocities of the same stars could show an inner pair as extra scatter; not tried.

Scripts: `scripts/` (s00_fetch, s02_real, s03_grid, pair_lib). Model: claude-sonnet-5-5.
