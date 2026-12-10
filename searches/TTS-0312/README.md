# TTS-0312: Do the four "depth trend" leads of known giants survive an aperture check? (Q-0124, step 2 of TTS-0274)

**Result: no candidate, no trend that holds up. Of the 4 depth-only leads from TTS-0274, none survives as a real slow change. TOI-1176.01 and TOI-1455.01 are instrumental (NASA's light curve shows the change, our own full-frame light curve does not). TOI-1361.01 and TOI-7179.01 do show a rise in our own light curve, but a constant dip planted in the same data drifts by as much from year to year, so they are unmeasured, not trends. The second half of the queue line (the 24 unmeasured stars and the next 40, with QLP/full-frame years) was not run in this slice and goes back to the queue.**

## Idea and prediction (written before the run)
TTS-0274 found 4 known giant-planet candidates whose transit depth changes by 1-15% a year while the duration stays the same. A real change in
orbit tilt would change the duration too, so this pattern looks like contamination or background correction. **Prediction:** in most of the four, the
change follows the per-sector crowding value or disappears in a different aperture. *Unmeasured* = a lead whose change in our own photometry is
no bigger than what a planted constant dip shows.

## What was done
1. **Crowding** (`scripts/crowd.py`, `data/crowding.json`): per-year depth from the SPOC light curve with the same fit as TTS-0274, next to the NASA crowding value
   (CROWDSAP) and flux fraction (FLFRCSAP) of the sectors in each year, and the depth with the crowding correction undone (depth x CROWDSAP).
2. **Own photometry** (`scripts/aperture.py`, `data/aperture.json`): TESScut full-frame images (shared cache), aperture on the target's own pixel, 1x1, 3x3 and 5x5 pixels,
   for the first and last years' sectors (1176: 56, 58 vs 84, 85; 1361: 56, 57 vs 83, 84; 7179: 56 vs 82, 83; 1455: 56, 58 vs 85, 86). Same ephemeris and shape as the SPOC fit, only depth fitted.
   Not crowding-corrected, so own depths run lower than SPOC's by about the crowding value.
3. **Control made for the signal** (`scripts/aperture_control.py`, `data/aperture_control.json`): real dip removed, a constant dip of the star's own depth planted at three other
   phases, the same early-versus-late comparison (12 trials: 4 stars x 3 phases, for SPOC and for own 3x3).
4. Sources: SPOC light curves and headers (MAST via lccache, shared cache), TESScut images. DIPLO 0.20.1 (newest official release, from PyPI), loader only; no gate was run.

## Results
| Star (TOI) | SPOC change, first to last year | Crowding explains | Own 3x3 change | Planted-dip control (own 3x3) | Call |
|---|---|---|---|---|---|
| TIC 230088370 (1176.01) | 5,733 to 4,915 ppm (-14%) | 48 ppm of 800 | 5,751 to 5,805 (+1%) | -0.5%, +4%, +7% | Instrumental: only NASA's curve shows it |
| TIC 277447970 (1361.01) | 4,633 to 5,235 (+13%) | 79 ppm of 500 | 4,127 to 4,426 (+7%) | -17%, +6%, +27% | Unmeasured: inside control spread |
| TIC 196201652 (7179.01) | 713 to 994 (+39%) | 16 ppm of 280 | 673 to 925 (+37%) | +1%, +29%, +31% | Unmeasured: inside control spread |
| TIC 387259626 (1455.01) | 16,107 to 15,716 (-2%) | 165 ppm of 350; 4.1 sigma falls to 1.7 | 15,658 to 15,961 (+2%) | -1.4%, 0%, +0.2% | No trend |

Numbers from `data/aperture.json`, `data/crowding.json`, `data/aperture_control.json`. The per-year trend sigmas in TTS-0274 (4 to 12.6) were too confident:
yearly errors do not include the star's slow variability, which moves a planted constant dip by up to 27% (TOI-1361) between the same sectors.
Only 3 years per star, 1-2 sectors per end, 4 stars: the control has 12 trials, so its spread is itself rough.
TOI-1176's own 1x1 aperture (6,021 late) is noisy (+-130 ppm) and says nothing either way.
**Prediction check:** held for 2 of 4 (1176, 1455), missed for 1361 and 7179, which the aperture check could not settle.

## Hunch (H-0312)
Hunch, not a finding: the SPOC depth drift in TOI-1176 is a processing-version effect. The data releases in its three years are 79-85, 103-112 and 115-119 (`data/crowding.json`),
and the same sectors from images show no drift. A reprocessed copy of the same sectors would test it.

## Not done
The 24 stars with too few years and the next 40 stars (QLP or own full-frame years) were not measured here: a new queue file carries them, reusing `searches/TTS-0274/scripts/trend.py`.
TRICERATOPS not run: nothing survived as a candidate.

## Suggested test improvements
None. (The overconfident yearly sigmas are in a new analysis script, not a DIPLO gate.)
