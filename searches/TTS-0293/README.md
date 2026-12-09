# TTS-0293: deep dive on Gaia DR4 1937497512876953472 (red dwarf G 216-43) and its orbit star HD 220821

**Result: the 4.09-day velocity signal does not hold up. The star's velocities are better explained by one slow, stretched orbit of about 1,800 to 2,800 days, which our own position fit and Gaia's own "velocity trend" row also point to. The star is a real binary (a hidden companion, probably a low-mass star), the pair with HD 220821 has been catalogued since 1894, and the hidden companion is not found by any earlier paper I could reach. Tier: Unconfirmed signal for a hidden companion; the 4.09-day period is dropped.** Follow-up queued as Q-0132.

## The system in plain words
Two stars 57 arcsec apart (about 2,000 AU at 35 pc), moving through space together. HD 220821 (Gaia DR4 1937497444158985344, a G2 star, Gaia magnitude 7.3) is itself double: a companion 0.46 arcsec away (16 AU, resolved by Gaia and known to double-star lists since 1998; the multiple-star catalogue gives about 44 years). The other star is a red dwarf (Gaia DR4 1937497512876953472, also called G 216-43, M4.5, magnitude 10.3). Gaia's positions of the red dwarf are very poorly behaved (RUWE 36.9), and a 2024 speckle survey found no companion, so something close and unseen was suspected.

## Prediction first
[PREDICTION.md](PREDICTION.md) was written before any new fit. Scored below.

| # | Prediction | Outcome |
|---|---|---|
| 1 | After the slow drift is removed the 4.09 d wobble will not stay significant | **Right.** p 0.14 to 0.31 with a stretched orbit removed (and not the best peak anyway) |
| 2 | If it survives, weak, with aliases scoring as well | Right: it survives only weakly; peaks at 4.9, 9.4, 10.7 d score as well or better |
| 3 | The drift fits a Keplerian near our 2,799 d astrometric orbit | **Partly right.** The velocities want 1,800 to 1,900 d (stretched, e 0.6 to 0.97); the position fit gives 2,435 d (1-sigma range 2,050 to 6,830) and cannot exclude 1,900 d |
| 4 | TESS shows no eclipse at 4.09 d | Right, but the data are too poor to say much (below) |
| 5 | Bound test stays a toss-up | Right, for a new reason: the G2 star's own orbit moves it by about as much as the margin |
| 6 | Tier stays Unconfirmed signal | Right |

## What was done (`scripts/`, `data/`)
1. `s01_rv_period.py`: the 43 usable per-visit velocities (same rule as TTS-0287/0290). Scan 1.5 to 300 days after removing a slow part (nothing, or polynomials of degree 2 to 5), against 1,000 fakes (fitted slow part plus noise at the quoted errors, and a second null with errors inflated until the slow-only fit has chi-square per degree of freedom 1). `data/rv_period.json`.
2. `s02_kepler.py`: a Keplerian (slow stretched orbit) fitted to the velocities on a grid of period 400 to 8,000 d, eccentricity and periastron time, best fits refined. `data/kepler.json`.
3. `s03_rv_kepler.py`: step 1 again with the Keplerian removed (two versions: free, and eccentricity capped at 0.6). `data/rv_period_kepler.json`.
4. `s04_outer.py`: our own orbit fit to the red dwarf's 102 Gaia passes (positions, same method as TTS-0257), profile of fit quality against period, errors rescaled. `data/T_outer_ccd.json`, `T_outer_jitter.json`. `s03_load.py` builds the passes; `s01_gaia_bulk.py` reads them from ESA's bulk Parquet files (`data/EpochAstrometryGoldenSample_*.parquet`).
5. `s05_orbit_crosscheck.py`: does the position-only orbit predict the velocity curve? `data/orbit_crosscheck.json`.
6. `s06_tess.py`: TESS light curves (TESS-SPOC full-frame and QLP) through the shared cache. `data/tess.json`.
7. `s07_bound.py`: bound test with allowance for the orbital motion of the G2 star's close companion. `data/bound.json`. Gaia's own rows for both stars (`data/dr4_rows.json`, ESA TAP; Heidelberg not needed).
8. The orbit star's velocities through `s01_rv_period.py` again (`data/rv_period_orbitstar.json`).
Literature: SIMBAD and VizieR (Harvard copies; the Strasbourg copies returned 404; ADS refused this machine with HTTP 403, so full-text paper mentions are **unmeasured**).

## What we found
- **The velocities swing by up to 8 km/s, far more than their errors (0.4 to 0.6 km/s).** The star is certainly a binary. Chi-square against a constant velocity is 1,147 for 42 degrees of freedom.
- **One stretched orbit explains most of it.** A Keplerian with period 1,807 d, eccentricity at its limit (0.97) and amplitude 12 km/s leaves chi-square 159 for 37 degrees of freedom (rms 1.06 km/s). Capping eccentricity at 0.6 gives period 1,892 d and chi-square 255. The orbit is a narrow dip near periastron seen twice (around days 1,775 and 3,580 after J2010), so the period and eccentricity are only loosely set; 2 turns is all the data cover.
- **4.09 d is not special.** Without a slow part it scores p 0.0025 (quoted errors) or 0.01 (inflated errors), but that is the effect of the slow variation, which any shuffle destroys. With the Keplerian removed its window p is 0.31 (free) or 0.14 (capped), and its best peak sits at 4.88 or 10.7 d with several others as strong; the 4.09 d wave amplitude falls to 0.75 to 1.1 km/s. Caveat: the Keplerian was held fixed in the fakes, which makes the p values slightly too small, so the conclusion "not significant" stands.
- **The position orbit and the velocity orbit probably describe the same thing.** Fitted to positions alone, the orbit is 2,435 d (1-sigma 2,050 to 6,830; the earlier 2,799 d is inside it); 1,913 d is 1.8 sigma away and 1,786 d 3.8 sigma away. Using only that position orbit's period, shape and timing, the velocities need just three more numbers and chi-square falls from 1,147 to 284 to 375. A random timing does as well 2 to 19% of the time (p 0.02 at 1,786 d, 0.06 at 1,913 d, 0.11 at 2,435 d, 0.19 at 2,794 d), so this agreement is suggestive, not proof. The velocity amplitude agrees at the longer periods (3.96 to 4.23 km/s fitted, 4.28 to 4.21 predicted from the positions at 2,435 and 2,794 d; 3.7 to 3.95 against 5.3 to 7.9 at the shorter periods), but the orientation angle of the orbit does not (about 70 to 100 degrees off).
- **Gaia itself flags it.** Gaia DR4 lists the red dwarf with a velocity trend (`nss_non_linear_spectro`, TrendSB1) but no orbit; no orbit in `nss_two_body_orbit`. So "not in Gaia's orbit tables" is true, but a trend is there.
- **TESS cannot help much.** TESS-SPOC full-frame: one sector (84), 1% scatter, a 14.7 d peak that is most likely a sector-length artefact (probably from the G=7.3 neighbour 57 arcsec away, which fills the pixels); unreliable. QLP (sectors 16 and 17, 1,419 points, 0.28% scatter): no power at 4.092 d or 6.008 d (shuffle p 0.97 and 0.94) and no eclipse deeper than 3 sigma (1,300 to 1,600 ppm, 2.8 sigma). No eclipse found, but with only 49 days of poor data this does not rule one out.
- **The orbit star's own signals are not confirmed either.** Gaia lists a 6.01 d orbit on HD 220821 (`OrbitalAlternative`, significance 5.4, the lowest class). Its 59 velocities vary far more than their errors (chi-square 907 for 53), but the strongest period is 62 d, which is Gaia's scanning cycle (63 d), and 6.0 d is one of many peaks of equal size (p 0.003 to 0.015 but not the best). Treat the 6.01 d orbit as unconfirmed; the close 0.46 arcsec companion (Gaia: `ResolvedPairLinear`, 16.3 AU) likely contaminates this star's measurements.
- **Bound or not?** Almost certainly physically related: only 2 sources (the two stars) within 10 degrees have matching motion and distance (pm within 20 mas/yr, parallax 26 to 31.5), so the chance of a random alignment is under 1e-5. The question "gravitationally bound" is a different one. Sideways speed difference is 1.24 km/s from catalogue motions; allowing for the red dwarf's own orbit and the G2 star's companion pulling it by 0.8 km/s gives 1.0 to 1.3 km/s against an escape speed of 1.3 km/s (for 2.0 to 2.9 Sun masses): 66 to 99% of draws below escape, depending on the orbit period and the unknown sign convention. The line-of-sight difference cannot be settled: HD 220821 swings by up to 3 to 4 km/s along our line of sight around its close companion (44-year orbit, unmeasured phase), as much as the margin. So the bound test cannot be completed from Gaia data; it is not evidence against.
- **Mass of the hidden companion: not measured** (it needs the red dwarf's own mass and a period that is settled).

## What is new
Not new: the red dwarf, the pair (WDS 23266+4520, discovered 1894; HD 220821 is itself a 0.4 arcsec double since 1998 and a triple in Tokovinin 2014), the high Gaia scatter (Gaia DR3 RUWE 32.6) and the missing speckle companion (POKEMON 2024).
Possibly new: a hidden companion of about 2 to 5 years' period on the red dwarf, constrained by two independent kinds of Gaia data (velocities and positions) that point to the same sort of orbit, and Gaia's own trend flag. I found no paper on a velocity period or orbit for G 216-43 (SIMBAD lists 21 papers, all catalogues or surveys), but ADS full text was unreachable: unmeasured.

## Tier
**Unconfirmed signal** (hidden companion on a multi-year orbit). The 4.09 d period is dropped. No case file, no code name (nothing here is a transit candidate; no case earned). Verdicts table: not written.

## What would settle it
(1) Three to five ground spectra of the red dwarf (G 10.3, a small telescope on a few nights each year) would fix the orbit: the stretched dip repeats about every 1,800 to 1,900 days (last expected around 2025, next around 2029 to 2030, but the period is loose), so a few spectra now would show the trend direction first. (2) More Gaia visits in DR5. (3) A published orbit for HD 220821's 0.4 arcsec pair would give its reflex velocity and finish the bound test. (4) An ADS full-text search for "G 216-43" and "LSPM J2326+4521".

## Not measured
ADS full text; any detailed TESS result (poor data); the red dwarf's mass; HD 220821's close-pair orbit and its line-of-sight motion; a joint fit of all velocities and positions with shared orbit elements (the angle conventions of the position constants could not be calibrated here, as in TTS-0257); a joint position fit of the pair.

## Suggested test improvements
1. Swarm velocity test: remove a slow Keplerian (or trend) before scanning for a short period, and report the slow part; shuffling raw velocities cannot tell a short wave from a slow orbit. This lead is the second case where a velocity period came from slow variation (first: TTS-0290 lead 571729798584813312, where velocity and position periods differed by 25%).
2. Bound test: when an orbit star is itself in a resolved pair (Gaia `nss_resolved_pair`), correct it to the pair's barycentre first, and drop the 3D speed test when that star's line-of-sight motion is unknown.

Sources: Gaia DR4 and DR3 tables from the ESA Gaia archive (9 Dec 2026), per-visit positions and velocities from ESA bulk files (cdn.gea.esac.esa.int), SIMBAD and VizieR Harvard copies, TESS-SPOC and QLP via the shared cache. Write-up by Claude (Sonnet 5.5). Earlier steps: [TTS-0287](../TTS-0287/README.md), [TTS-0290](../TTS-0290/README.md).
