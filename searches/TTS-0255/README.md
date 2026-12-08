# TTS-0255: Fastest-moving stars in Gaia DR4

**Result: no fast star found. The "fast" stars are an artifact of a Gaia DR4 parallax offset: measured on quasars it is about -0.052 mas, and with it corrected 0 of 85,011 stars are fast (lower 95% bound above 550 km/s). The one known-answer check we could try did not work.**

Date: 8 Dec 2026 (PT, run 11 PM 7 Dec to 8 AM 8 Dec). Sources: ESA Gaia archive TAP (`gea.esac.esa.int/tap-server`, `gaiadr4.gaia_source`), answered every query; no fallback needed. SIMBAD at CDS gave a 404 page, so the Harvard copy (`simbad.cfa.harvard.edu`) was used for the name look-up. No DIPLO code was used (pure Gaia astrometry).

## What was done
1. **Selection (in ADQL, ESA archive):** DR4 stars with a Gaia radial velocity, parallax/error > 5, RUWE < 1.4, RV error < 10 km/s, at least 10 RV transits, RVS spectrum S/N > 15, expected RV S/N > 5, RV goodness-of-fit < 4, and a Sun-relative speed above 400 km/s. Result: 85,011 stars (`scripts/slice.py`, `slice2.py`; the archive cuts sync answers at 50,000 rows, so the sky was sliced by source id; slices that hit a power-of-two row cap were re-cut finer).
   With only light cuts (no RV quality gates) 360,477 stars pass at Sun-relative 500 km/s; the quality gates alone remove most of those.
2. **Speed with errors (`scripts/speeds.py`, `speeds2.py`):** Monte Carlo (600 draws per star) over parallax (plus 0.01 mas extra systematic), proper motion (with correlation) and RV, into Galactic coordinates (Sun at 8.122 kpc, speed (12.9, 245.6, 7.78) km/s). Distance prior d² exp(-d/L) with L = 3 kpc (6 kpc checked). A star is "fast" if the 2.5% lower end of its speed is above 550 km/s (a flat, conservative escape speed; the true value is lower far from the centre).
3. **Controls:** (a) shuffle RVs within 20-degree sky cells and redo everything; (b) shift every parallax by a plausible zero-point offset.

## Numbers (all from `data/*.csv`, produced by the scripts here)
| Condition | stars with lower 95% speed > 550 km/s |
|---|---|
| Parallaxes as published | 400 of 85,011 |
| RVs shuffled between stars (null) | 430 |
| Parallax +0.017 mas (the DR3 zero-point size) | 48 |
| Parallax +0.030 mas | 8 |

- The shuffled-RV null gives as many "fast" stars as the real data (430 vs 400, same counts to within noise), and 99.8% of the flagged stars have a sideways speed larger than their RV. So their speed comes from proper motion divided by a tiny parallax (0.05 to 0.07 mas), not from anything the RV says.
- 70% of the flagged stars lie within 30 degrees of the Galactic centre (55% of the whole sample does), at G about 12.5 to 13.9, parallax S/N 5 to 10. A parallax measured slightly too small in a crowded field turns an ordinary bulge star into a 1,000 km/s one. Selecting on S/N > 5 and a high speed picks exactly those.
- A parallax shift of 0.017 mas removes 88% of them. The DR4 zero point is not known to us; this is the main uncertainty and it decides the whole result. Under the pessimistic rule we judge by the less favourable credible zero point.
- The 8 stars that survive +0.030 mas are listed first in `data/robust_to_zero_point_48.csv` (48 survive +0.017). **None is called a candidate:** nothing in the 8 has been checked for binarity, a better photometric distance, or published lists. Prior-art look-up (SIMBAD, published hypervelocity and runaway lists) was **not done: unmeasured**.

## Follow-up (8 Dec, 7 AM to 9 AM PT): the parallax offset, measured
Quasars have a true parallax of zero, so their published parallaxes show Gaia's offset directly. From 26,513 Gaia reference-frame quasars with parallax error < 0.15 mas and RUWE < 1.4 (ESA archive, `scripts/qso_offset.py`, `data/qso_parallaxes.csv`; **only 8 of 28 sky slices answered**, the rest timed out or errored, so sky coverage is partial):
- Weighted mean parallax **-0.0522 +/- 0.0006 mas** (statistical error only). By sky: |b| < 10: -0.048, 10-20: -0.053, 20-40: -0.053, over 40: -0.051. By brightness: G < 17 (only 612 quasars): -0.059; 17-18: -0.053; 18-19: -0.051; over 19: -0.045. That is three times the DR3 offset (-0.017).
- Caveats: quasars are blue and faint (almost none brighter than G 17), while the flagged stars are G 12.5-14 and red; the offset depends on magnitude and colour, so -0.05 to -0.06 is an estimate for bright stars, not a measurement of them. It was not checked against a published DR4 recipe.
- With the true parallax = published + 0.052 mas (0.059 as a second case), distance prior L 3 and 6 kpc, **0 stars have a lower 95% speed above 550 km/s and none has P(speed above 550) over 0.95**. Stars whose middle value alone is above 550: 16 (L 3 kpc) and 23 (L 6 kpc) at +0.052; 5 and 6 at +0.059. They are not distinguishable from noise-level speeds and are not followed up.
- So the first-round "400 fast stars" were a parallax-offset artifact, as suspected. This is a null result for this selection, not proof no fast star exists: stars without a Gaia RV, fainter than the RVS limit, or with unreliable RVs are outside it.

### Update (8 Dec, 10 AM PT): all 28 sky slices pulled
`scripts/qso_offset_fill.py` pulled the missing slices (in quarter-slices, all answered). Now 203,350 Gaia reference-frame quasars (parallax error < 0.15 mas, RUWE < 1.4): weighted mean offset **-0.0526 +/- 0.0002 mas** (statistical only). Summary by brightness, latitude and longitude: `data/qso_offset_map_summary.csv` (the full quasar table is 12 MB, regenerate with the scripts).
- By brightness: G 10-16: -0.060 (560 quasars); 16-17: -0.058; 17-18: -0.055; 18-19: -0.050; 19-21: -0.047. The offset grows more negative toward brighter stars, so for the G 12.5-14 stars flagged in round one it is likely -0.06 or larger (an extrapolation: almost no quasars are that bright). The correction used in the main test (+0.052, +0.059) already covers this and left 0 fast stars.
- By sky: |b| < 10: -0.049, 10-20: -0.052, 20-40: -0.053, 40-60: -0.053, over 60: -0.053; by longitude: -0.050 (0-90), -0.054 (90-180), -0.055 (180-270), -0.051 (270-360). Weak sky dependence, about 0.005 mas.
- Not measured: dependence on colour (red giants), which is the type flagged here, because the quasar table has no colour in this pull.

## Known-answer check: not passed
- S5-HVS1 and the other fast stars in the Brown et al. list are far fainter than Gaia's RVS limit, so a Gaia-RV search cannot see them. Not measured here.
- HD 271791 (hyper-runaway, G 12.2, Gaia source 5284151216932205312): its DR4 row has no `radial_velocity`, and its parallax is -0.010 +/- 0.006 mas, so this selection drops it. The method did not recover the one RVS-bright known answer it was tested on. The pipeline is therefore **not validated on any known fast star**; every "fast star" statement above is a statement about the selection, not a find.

## Not done (unmeasured, not a pass)
- TESS cross-check of survivors (nothing survives the zero-point shift convincingly).
- Binary check on the RV (RV variability flags, `rv_assumed_sb2`, `fraction_double_lined` are in the pulled files but not used).
- Orbit back-tracing to the Galactic centre or a cluster.
- Photometric distances to settle which small parallaxes are wrong.
- Gaia DR3 as a second release for the same stars.
- Stars faint in RVS, or with only parallax and proper motion plus a spectroscopic RV from another survey.

## Suggested test improvements
1. Use DR4's own zero-point correction (or a published one) once its recipe is known; our result swings from 400 to 8 on that alone.
2. Fit distance with a Gaia photometric (G, colour, extinction) prior instead of a plain density prior.
3. Add a known-answer set that actually has Gaia RVs (published Gaia-RV runaways) before trusting any new fast star.
4. A null that breaks the parallax (shuffling RV did not test the part that drives the result).
