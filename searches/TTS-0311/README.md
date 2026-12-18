# TTS-0311: Gaia speed-only companions, the last 368 matched stars (Gaia B15d, Q-0123)

**Result: one unlisted lead, no candidate. Of 328 stars searched, 2 showed dips at Gaia's period that the upside-down copy did not match. One (TIC 308778563) is already a NASA-listed signal at that period. The other, TIC 408249197, is unlisted: 0.34% dips every 4.29 days, matching Gaia's orbit. It has passed only cheap tests, so it is an unconfirmed signal for now. About 59 transiting companions were expected if every Gaia orbit were a Jupiter-sized companion; the fake-dip test found 91% of planted dips, so the shortfall is real for this sample. 40 stars have no NASA 2-minute light curve and are unmeasured.**

## Idea and prediction (written before the run)
Gaia saw these stars swing toward and away from us every 1 to 35 days. A planet or brown dwarf could cause that, and if it
crosses the star, TESS sees a dip at the same period. Earlier slices (TTS-0166, TTS-0273) found only a handful where about 68 and 60 were expected (hunch H-0166).
**Prediction:** this last slice also shows only a few dips at Gaia's period and none that are new. **Unmeasured:** stars with no usable light curve.
**Prediction missed in part:** one unlisted match survived the cheap tests.

## What was done (scripts/, same as TTS-0273)
1. **Sample.** The 368 TIC-matched stars TTS-0166 left over that TTS-0273 did not take (Tmag 10.51-11.00, `data/remaining.csv`, `sample.csv`).
2. **Pre-filter not completed.** `tools/prefilter.py` ran about 25 minutes with no output (the archives it reads were slow) and was stopped, so the stars were **not** screened against published lists first. Instead the 7 stars that matched anything got the list checks below. Other stars' list status is unmeasured, which does not matter for a no-match star.
3. **Search.** DIPLO 0.20.1 (newest official release, release commit `6e5aa99e`, source PyPI), `periodic.search` 0.5-62 d, real and upside-down light curves with identical settings, cuts from `periodic_gates_v11` (coherent 14.86, semi 12.0). A peak matches if within max(3 sigma, 1%) of Gaia's period, half or double (the TTS-0161/0166/0273 rule, set before). **328 stars measured; 40 have no TESS-SPOC light curve (`NoLightCurve`): unmeasured** (QLP and TESScut not tried; list in `numbers.json`).
4. **Chance level.** 20 decoy periods per star: 33 of 6,560 windows matched on real curves (0.5%) and 30 of 6,560 on upside-down ones (0.5%).
5. **Planted fakes.** One Jupiter-sized transit per star at Gaia's period: **298 of 328 found (91%, 95% range 87-94%)** (`inject.csv`).

## Results (`matches.csv`, `numbers.json`)
6 stars matched Gaia's period on real curves (1.8%, 95% range 0.8-3.9%), and 5 on upside-down ones (1.5%, 0.7-3.5%). Four of the 6 real matches also appear upside down, so they are ordinary variability, not transits (59353779, 41087304, 289999783, 140350936). **Real only: 2 stars (0.6%, 95% range 0.2-2.2%).**

| TIC | Gaia P (d) | Match | Reading |
| --- | --- | --- | --- |
| 308778563 | 6.8600 | dip 0.27%, 5.6 h, at P (6.859), score 26.9 | Already listed: TOI/CTOI periods 6.85813 and 6.85885 and a SPOC TCE at 6.85719 (`catalogues.csv`, TOI/CTOI/TCE lists fetched 10 Dec 2026). Not a new signal. Gaia says minimum companion about 71 Jupiter masses, so a small star or brown dwarf; not vetted here. |
| 408249197 | 4.2949 | dip 0.30-0.34%, 1.6 h, at P (4.2941-4.2957), score 52.7 | **Unlisted lead.** On no TOI, CTOI or SPOC TCE list, no TESS eclipsing-binary entry, no VSX entry within 120", and no TESS-SPOC full-frame detection report (MAST, fetched 10 Dec 2026). |
| 59353779, 41087304, 289999783, 140350936 | various | at P/2 or 2P, also found upside down | Not transit-like: the upside-down copy gives the same peaks. Ignored. |

### TIC 408249197, cheap checks (`scripts/s09_oddeven.py`, `oddeven.log`)
Star: Tmag 10.89, 6222 K, radius 2.07 Suns, nearby light 0.5% of the star's (contamination ratio 0.0048). Gaia: period 4.294875 d, eccentricity 0.70, minimum mass about 46 Jupiter masses.
- Depth from the data: 0.34% (+-0.01%) over 10 transits in 2 sectors (4 and 31); per sector 0.30% and 0.35%, so it repeats.
- Odd 0.354% vs even 0.313% (difference 0.041 +- 0.022 percentage points, under 2 sigma): consistent.
- No dip at phase 0.5 (-0.02 +- 0.02 percentage points; with Gaia's eccentricity 0.7 a second eclipse would not sit there anyway).
- Size: a 0.34% dip on a 2.07-sun star is a companion about 1.1 Jupiter radii wide, which fits a hot Jupiter or a brown dwarf. Gaia's minimum mass of 46 Jupiter masses says brown dwarf or very small star.
- **Not yet run:** pixel test (is the dip on this star?), LEO-Vetter, TRICERATOPS (queued, rule 5), literature look-up (no case opened). Until then it is an **Unconfirmed signal**, and a case would start only after those pass. When in doubt it stays down-tiered: a 46-Jupiter-mass companion may also be an unseen star, which a planet vetting would flag.

## Hunch follow-up
Tests H-0273 (raised in TTS-0273): **held up.** HELD UP IF was fewer than 5 planet-like dips at Gaia's period among the measured stars, with planted fakes recovered at 70% or more. Here 1 unlisted real-only match (TIC 408249197, still only cheap-tested) and 1 already-listed one among 328 measured stars (`matches.csv`), and fakes recovered 298 of 328 (91%, 95% range 87-94%, `inject.csv`). "Held up" leaves it a lead, not a finding.

## Hunch
Hunch, not a finding: if each of the 328 stars had a Jupiter-size companion on Gaia's orbit, the transit-odds sum is 65.4 (about 59 expected at 91% recovery; from `sample.csv`, `inject.csv`). One unlisted dip was found (plus one already listed). Across TTS-0166, TTS-0273 and this run, most short speed-only Gaia orbits on bright stars either do not line up with our view or are not companions. This is the same lead as H-0273 (raised in TTS-0273, tested here); no new hunch file.

## Unmeasured
40 stars with no TESS-SPOC light curve (`numbers.json`); list pre-filter did not complete (above); 22,186 stars with no TIC match (TTS-0166); pixel test, LEO-Vetter, TRICERATOPS for TIC 408249197.

## Suggested test improvements
None.

## Follow-up on TIC 408249197 (Q-0144, 18 Dec 2026): ruled out as a planet-sized companion
**Result: the dip is real and on this star, but it does not look like a planet crossing it. Two vetting tests fail, so the lead is Ruled out as a planet candidate. Most likely a grazing eclipse by a brown dwarf or small star, in line with Gaia's 46-Jupiter-mass minimum.** (DIPLO 0.20.1, `deep_tests_v17`, `scripts/s10_deep.py`, full output `data/deep_408249197.json`.)
- **Failed: star density.** The transit shape reads the star as 0.62 of solar density; the star measured from Gaia and 2MASS is 0.17 (3.7 times off), with an impact parameter of 0.98 (a near-miss, edge-of-the-star crossing). A circular orbit does not explain it; an orbit with eccentricity of at least 0.41 would, and Gaia gives 0.70, so this alone is not decisive.
- **Failed: shape.** A V shape or a large body fits better than a flat-bottomed planet transit (difference in fit -11.8). A V shape is what a grazing eclipse by a larger object looks like.
- **Passed: pixel test.** The target is the best host (score 29.2), so the dip is not a neighbour's.
- **Recorded only:** the split-half test passes (the dips repeat in held-out data, S/N 19.9 over 5 dips). LEO-Vetter flags a false positive. Gaia's RUWE is 2.52 (flagged: the star is not a clean single star).
- **Not run:** TRICERATOPS (not needed once two tests fail; rule 5 covers survivors only) and the literature look-up. Both are unmeasured. Gaia, LAMOST and Kepler give no extra information for this sky position.
- Tier: Ruled out as a planet candidate (an Unconfirmed signal only as a possible brown-dwarf or low-mass-star eclipse). No case opened.
