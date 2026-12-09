# TTS-0284: The other 179 wide pairs, put through the Swarm tests

**Result: of the 179 further pairs from the 150 arcsec ring, 7 pass both velocity tests as bound for the first time (none of the 50 in TTS-0258 did), 18 pass at least one, 25 fail both, and 89 cannot be graded because a star has too few velocity visits. 162 of the 179 are already on a published pair list, so this mostly counts known systems; 17 are on none of the four lists. All 7 bound pairs are known WDS doubles. All stay Unconfirmed signals.**

## Idea
The 150 arcsec ring (TTS-0254) found 228 pairs of Gaia stars that each have a solved orbit and sit side by side, against about 3 per shifted sky by chance. TTS-0258 to TTS-0283 put 50 of them through every test we have. This search runs the same tests, unchanged, on the other 179 (the ring list minus those 50; one of the 50 was not in the 150 arcsec list, so it is 179 here, not 178), so the whole ring is catalogued the same way. The new ids are `SWM-051` to `SWM-229`, in order of first Gaia id.

## Prediction
No number was written down before the run, so none is claimed. The only stated expectation was that the tests would behave as on the 50: most pairs that can be graded would be found not bound or unsettled, and the shifted-sky control would stay near 3 pairs a sky. The first half is not what we saw (see Result).

## What was done (scripts in `scripts/`, in order; the rules are the ones written for the 50, copied unchanged)
1. `pairs.json`: the 179 pairs and their 357 stars (from `../TTS-0254/data/wide_real.json`).
2. Our own orbit refit of all 357 stars from Gaia's per-visit positions, with 60 shuffled copies each (GitHub Actions, the TTS-0254 refit workflow, run 48332031651; `data/refit/`). Result: 204 orbits recovered, 105 trend only, 22 nothing beyond a straight line, 26 not measured (no per-visit positions published).
3. `s02_catalog.py`, `s03_pair_tests.py`, `s03b_merge.py`: star counts and the five cheap pair tests; `s03b_merge.py` applies the grade rule TTS-0258 used (re-derived from its table; it reproduces all 50 of its grades).
4. `s04_rv_fetch.py`, `s05_rv_fit.py`, `s06_los.py`, `s07_regrade.py`: the radial-velocity checks of TTS-0259 (companion periods seen in the velocities; line-of-sight half of the 3D speed test with a blending allowance).
5. `s08_scan.py`, `s09_strict.py`: the clean-visit cut of TTS-0283 (Seth Ruble's idea) and the motion-correction flag check.
6. `s10a_prior_art_pairs.py`, `s10_prior_art.py`: Washington Double Star, Tokovinin's Multiple Star Catalog, El-Badry's wide binaries, SB9 (VizieR Harvard; all four positive controls passed). A list entry within the search radius counts as "listed"; the 7 bound pairs were matched by hand, the other listed pairs were not, so some may be a different pair.
7. `s11_final.py`: one table, `data/swarm_catalog_v4.csv`.

## Numbers
- **Star counts:** 78 of the 179 pairs have 4 or more solid bodies; 12 have 5 or more (SWM-085, 102, 103, 121, 132, 136, 150, 174, 176, 181, 200, 209). Counts are bodies found by wobble and velocity, not stars seen in images.
- **Cheap tests, then velocity regrade, then both speed tests:** 40 hold in the cheap tests, 84 doubtful, 55 not settled.
- **Speed tests (all visits with a blending allowance, then clean visits only):** bound in both 7 (SWM-065, 072, 102, 109, 160, 202, 214); bound in one and unsettled or unmeasured in the other 11; not bound in both 25; not bound in one 13; unsettled in both 18; unmeasured in both 89.
- **Of the 7 bound in both:** SWM-072, 102, 160 and 214 also hold in the cheap tests with 4 or 5 solid bodies; SWM-065, 109 and 202 have only 3 solid bodies. Only SWM-072 and 214 have the motion-correction flag the same on both stars; in the other 5 it is on one star only, which Ruble estimates can move a speed gap by up to about 0.6 km/s (not measured here).
- **Beyond 30 arcsec:** 33 of the 179; only one of them (SWM-202, 41 arcsec) is bound by a speed test, because far pairs rarely have enough clean visits.
- **Prior art (corrected 9 Dec 2026):** 162 of the 179 pairs are on at least one of the four lists (WDS 103, El-Badry 97, MSC 45, SB9 10); 17 are on none (SWM-073, 074, 086, 090, 092, 097, 113, 136, 141, 147, 158, 172, 176, 188, 196, 198, 218). All but a few of the 17 are more than 34 arcsec apart, where the lists have least coverage, and most fail or cannot pass a speed test. The only unlisted pairs that hold in the cheap tests with 4 or more solid bodies are SWM-113 (54 arcsec, 3D unsettled) and SWM-198 (41 arcsec, speed test unmeasured); SWM-176 has 5 solid bodies but its cheap tests are unmeasured. *The first version of this paragraph named different pairs (SWM-178, 226 and others) because the prior-art step numbered the pairs in a different order from the catalogue; the lookup was re-run against the catalogue's own order and the table, README and runs entry corrected in the same PR as this note.*
- **The 7 pairs bound in both tests were matched by hand against the lists (9 Dec 2026):** all 7 are known visual doubles in the Washington Double Star catalogue with a matching separation (SWM-065 LDS 1752, 3.2 arcsec; SWM-072 A 404, 3.8-4.1 arcsec against our 4.57, a 14th-magnitude partner; SWM-102 LDS 845, 5.5-6.3 arcsec, also in El-Badry's list at 6.54; SWM-109 SKF 418 AC, 13.5 arcsec; SWM-160 HJ 3572, 20-20.7 arcsec; SWM-202 H 5 58, 41-42 arcsec; SWM-214 STF 450 AB, 5.7-6.3 arcsec). So the "bound" verdict agrees with known binaries, which says the speed test passes real pairs; it does not make the pairs new. What may be new is the hidden-companion count on each star, which we have not looked up. Motion-correction flag: the same on both stars for SWM-072 and 214, on one star only for 065, 102, 109, 160 and 202.

## Limits
- "Bound" means the 3D speed gap, with its error, stays under the escape speed from the sky-projected distance and Gaia's masses (2 Suns assumed when not listed). It is a test result, not proof.
- **Control for the speed tests (added 9 Dec 2026):** the 38 chance pairs the 150 arcsec ring finds on the 12 shifted skies went through the same velocity tests, with the same scripts and the separation taken from the shifted position (`control/`). Result: 0 of 38 bound in either speed test (under 3/38, 95% upper limit about 8%); all-visits test 19 not bound, 1 unsettled, 18 unmeasured; clean-visit test 16 not bound, 1 unsettled, 21 unmeasured. So a chance pair did not pass as bound here, but only 20 control pairs could be graded, so the false-alarm rate is loosely pinned. Control star counts use Gaia's own orbit table without our refit.
- 89 pairs have too few velocity visits on a star to be graded: they are unmeasured, not failed and not passed.
- 26 stars have no per-visit positions, so their orbits come from Gaia's table alone.
- Counts and grades follow the rules fixed for the 50; two of those rules were added after seeing the first results (see `../TTS-0258/SWARM_METHOD.md`).
- No candidate is called a planet and nothing is called validated. Every pair here is an Unconfirmed signal.

## Suggested test improvements
- Measure the motion-correction flag's effect on a speed gap, so a lopsided pair can be graded rather than only flagged.
- Draw more control skies so more than 20 control pairs can be graded.
- Hand-match the other listed pairs (the 7 bound ones are done), and look up the four-body structure of the pairs already on El-Badry's list.
- Get more velocity visits (ground-based spectra) for the 89 ungraded pairs, starting with the 5-body ones.

Hunch: none this run. Sources: ESA Gaia DR4 bulk files and ESA TAP (the ESA copy answered every query; no fallback was needed), VizieR Harvard, SIMBAD Harvard, 9 Dec 2026. Write-up by Claude (Sonnet 5.5).
