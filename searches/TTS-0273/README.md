# TTS-0273: Gaia speed-only companions, the next 327 stars (Gaia B15d)

**Result: no candidate. Of 298 stars searched, 3 showed dips at Gaia's period (or half or double it), and none looks like a planet: one is a very variable star, one is a pair of eclipsing stars, one is a tiny wave. About 60 transiting companions were expected if every Gaia orbit were a Jupiter-sized companion; the fake-dip test found 90% of planted dips, so the shortfall is real for this sample. 29 stars had no NASA 2-minute light curve and are unmeasured.**

## Idea and prediction (written before the run)
Gaia saw these stars swing toward and away from us every 1 to 35 days. A planet or brown dwarf could cause that, and if it
crosses the star, TESS sees a dip at the same period. TTS-0166 searched the 286 brightest such stars and found 2 transiting
companions where about 68 were expected (hunch H-0166). **Prediction:** the fainter next slice also shows only a handful of
dips at Gaia's period and none that are new. **Unmeasured:** stars with no usable light curve.

## What was done (scripts/, same as TTS-0166 except where stated)
1. **Sample.** The next-brightest 330 of the 698 TIC-matched stars TTS-0166 left over (`data/candidates330.csv`, Tmag 9.69-10.51,
   dwarfs, minimum companion mass under 80 Jupiter masses). `tools/prefilter.py` removed 3 already on published lists (two with Gaia/VSX eclipsing-binary entries at 0.6075 d and 0.5972 d, one an ASAS-SN eclipsing star at 0.2812 d), leaving **327**
   (`data/pf_a`, `data/pf_b`). Lists used: Gaia DR4 (Heidelberg), VizieR Harvard, SIMBAD Harvard. The `known_binary`
   column only repeats the Gaia orbit that selected each star, so it did not exclude anything.
2. **Search.** DIPLO 0.17.1 (newest official release, release commit `0e0f71c5`), `periodic.search` 0.5-62 d, real and
   upside-down light curves with identical settings, cuts from `periodic_gates_v11` (coherent 14.86, semi 12.0, the same
   numbers as v8). A peak matches if within max(3 sigma, 1%) of Gaia's period, half or double (the TTS-0161/0166 rule,
   set before). **298 stars measured; 29 have no TESS-SPOC light curve (`NoLightCurve`): unmeasured** (QLP/TESScut not tried).
3. **Chance level.** 20 decoy periods per star: 30 of 5,960 windows matched on real curves (0.5%) and 29 of 5,960 on upside-down ones (0.5%).
4. **Planted fakes.** One Jupiter-sized transit per star at Gaia's period: **269 of 298 found (90%, 95% range 86-93%)** (`inject.csv`).
5. **Cheap checks on the 3 matches** (`catalogues.csv`): TOI/CTOI/TCE lists, TESS eclipsing-binary list, VSX within 120". All answered; none is listed. Not run on the other stars (no match to check).

## Results (`matches.csv`, `numbers.json`)
Stars matching Gaia's period: **3 of 298 real (1.0%, 95% range 0.3-2.9%) and 0 of 298 upside-down.**

| TIC | Gaia P (d) | Match | Reading |
| --- | --- | --- | --- |
| 68748419 | 0.5615 | dip 0.29% at 2x (1.1138 d), scores 29 and 23 | Very variable star (scatter 0.85%); odd and even dips equal (0.043% vs 0.052%), no dip at half phase. Looks like a close eclipsing pair or contact binary, not a planet. Unlisted in TOI/TCE/VSX. Unconfirmed signal at most. |
| 156852180 | 2.7389 | 0.02% wave at P/2, score 13.8 | Barely above the cut, depth 190 ppm: too small to be a Jupiter-size companion. Ignored. |
| 73335624 | 2.2950 | 0.1% dips at 2x (4.589 d), score 15.5 | An equal dip at half phase (0.11%): an eclipsing pair with two alike eclipses. Not a planet. |

No star passed as a candidate, so no TRICERATOPS run was queued and no case opened.

## Hunch
Hunch, not a finding: if each of the 298 stars had a Jupiter-size companion on Gaia's orbit, the sum of transit odds is 66.8
(about 60 expected at 90% recovery; from `sample.csv`, `inject.csv`). Zero planet-like dips were found. As in TTS-0166
(2 of ~68), most short speed-only Gaia orbits on bright stars either do not line up with our view or are not companions.
The transit-odds sum assumes circular orbits and a Jupiter-size companion, so it is crude. This is the same lead as H-0166;
no new hunch file.

## Unmeasured
29 matched stars with no TESS-SPOC light curve (list in `numbers.json`); 22,186 stars with no TIC match (TTS-0166); 368 matched fainter stars (Tmag 10.5-11.0) still unsearched; QLP and TESScut not tried.

## Suggested test improvements
None.
