# TTS-0189: Do the stars that do not dip at Gaia's period already have a spectroscopic orbit at that period? (hunch test H-0170/0174/0175/0176)

**Result: the hunch did not hold up. Of 734 stars that do not dip at Gaia's period, 144 (20%, 95% range 17-23%) already have a Gaia DR3 spectroscopic orbit at the same period, far below the half the hunch needed. The 153 stars that do dip show 41 (27%, 20-34%), so the two groups differ little. No candidate, no change to any test.**

## The idea in plain words
Gaia's new release lists stars whose position wobbles on a short orbit seen almost edge-on. Earlier runs (TTS-0170 to TTS-0176) looked in TESS for the eclipses such an orbit should cause, and most stars showed none. The hunch said the periods are probably real, and the missing eclipses come from the tilt or a dark partner, because 4 of 7 leads in TTS-0170 already had an independent speed (spectroscopic) orbit from Gaia's previous release (DR3) at the same period. This run checks that across all six slices: if the periods are real, most non-dipping stars should also have such a speed orbit.

## What was done
1. **Sample.** All 960 stars of TTS-0170, 0172, 0173, 0174, 0175 and 0176 (160 each; TTS-0171 is not an edge-on slice). The 175 stars of TTS-0169 to 0173 that were unmeasured the first time use their TTS-0180 QLP re-run label.
2. **Groups.** Non-dipping = "no dips at Gaia period" (734). Dipping = uncatalogued eclipse leads, known eclipsing binaries and NASA-known stars (153). 4 stars with light from a known nearby variable and 69 still unmeasured stars (no usable light curve) are left out of both groups.
3. **Look-up.** Gaia DR3 `nss_two_body_orbit` by source id (ESA archive). 959 of the 960 DR4 ids are also DR3 ids. A match is a DR3 orbit with period within 3% of Gaia's DR4 period (the 144 non-dipping matches all agree within 0.6%; doubling and halving added none). Written before looking.
4. **Held up if** more than half of the non-dipping stars have a DR3 orbit at Gaia's period.

## Result (`data/numbers.json`, `data/merged.csv`)
| | Non-dipping | Dipping |
|---|---|---|
| Stars | 734 | 153 |
| DR3 orbit at Gaia's period | 144 (20%, 95% 17-23%) | 41 (27%, 20-34%) |
| Same, stars brighter than G 13.5 only | 144 of 575 (25%, 22-29%) | 41 of 132 (31%, 24-39%) |

The hunch needed more than half. It got a fifth.

## What this does not say
DR3 spectroscopic orbits exist only for bright stars: the faintest star here with one is G 13.2, and 237 of the 960 stars are fainter than G 13.5, so for those the test cannot say anything (0 matches there tells us about the survey, not the stars). Among the brighter stars the share is 25%, still far below half. A missing DR3 orbit does not mean the period is wrong. So the test does not show these periods are wrong or that they are real; it only shows that most non-dipping stars have no earlier speed orbit to back them up. The small excess among dipping stars (27% vs 20%) lies inside overlapping ranges.

## Hunch follow-up
H-0170/0174/0175/0176: **did not hold up.** 144 of 734 non-dipping stars (20%, 95% range 17-23%; `data/numbers.json`) have a DR3 orbit at Gaia's period, against the more than half the hunch required.

## Hunch
none this run.

## Suggested test improvements
none. (This run measured a catalogue overlap, not a gate.)

## Sources and files
Gaia DR3 `nss_two_body_orbit` and `gaia_source` via ESA TAP (gea.esac.esa.int), fetched 5 Dec 2026 about 14:55 UTC; no archive was down. Class labels come from the earlier slices' `data/stars.csv` and TTS-0180. Data: `data/`. Code: `scripts/` (`q.py` builds the pool and fetches orbits, `an.py` computes the table; edit the paths for another machine).
