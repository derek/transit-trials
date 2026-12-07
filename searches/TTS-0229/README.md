# TTS-0229: Curiosity C-0012, do Gaia's speed measurements show TIC 99146025's dip comes from a second star?

**Result: yes, it is two stars.** Gaia DR4 measured how fast TIC 99146025 (Gaia-TROI-01004) moves toward and away
from us 84 times between September 2014 and November 2019. Searched on their own, with no TESS input, the speeds
repeat every 3.0156 days, the same rhythm as the TESS dip (3.01534 days). None of 2,000 scrambled copies of the data
came close. Folded on the TESS rhythm, the star swings by ±25.8 ± 1.9 km/s and crosses its middle speed 0.009 of an
orbit from mid-dip, moving the way it must if a companion passes in front of it. That swing needs a companion of
**0.24 Sun masses** (95% range 0.17-0.31), about 250 Jupiter masses: a small red dwarf star. A Jupiter-mass planet
would swing the star by about 0.11 km/s. Planet verdict unchanged: ruled out (TTS-0192).

This was prompted by an outside write-up of this star that reported the same speed result. We recomputed it from
Gaia's raw files rather than copy it, under a rule written before the fit (`data/RULE_WRITTEN_FIRST.md`).

![Gaia speeds folded on the TESS rhythm, and the speed-only period search](figure.png)

## What we did
1. `scripts/s01_gaia_bulk.py`: read this star's rows (source 2931066178799941888) from Gaia DR4's bulk files,
   table `Spectroscopy/RvsEpochParametersSingle`, by HTTP range reads (the same method as TTS-0224; `rr.py` copied
   unchanged). 84 rows; 82 valid after dropping 1 flagged invalid and 1 flagged outlier. Gaia's own orbit table
   `Spectroscopy/RvsTwoBodyOrbit` has no row for this star.
2. `scripts/s02_fit.py`: (a) a sine search of the speeds alone, periods 0.3-60 days; (b) 2,000 copies with the speeds
   shuffled among the same times, to see how strong a peak chance gives; (c) a fit at the TESS period and dip time
   (`searches/TTS-0224/data/tess_ephemeris.json`) with an extra-scatter term; (d) the companion's mass from the swing,
   using the TIC v8.2 mass of the big star, 1.37 Sun masses with a 20% error (VizieR Harvard copy; the MAST catalogue
   service gave an empty answer), and an edge-on orbit (it eclipses). Output `data/rv_result.json`.
3. `scripts/s03_figure.py`: `figure.png`. `scripts/s04_record.py`: verdicts rows (run `2026-12-07_curiosity-C-0012_bac95d`):
   `gaia.dr4_rv_swing` fail (95% upper bound on K 29.5 km/s), `gaia.dr4_nss` information, and the verdict row.

## Numbers (`data/rv_result.json`)
| Check | Result | Rule (written first) |
|---|---|---|
| Strongest period in the speeds alone | 3.01558 d (0.008% from TESS's 3.01534 d) | within 0.1% of P, P/2 or 2P |
| Scrambled copies reaching that peak | 0 of 2,000 (under 3 in 2,000); their 99.9th percentile is 0.34 vs 0.69 real | fewer than 1 in 1,000 |
| Swing K at the TESS rhythm | 25.8 ± 1.9 km/s | |
| Companion mass | 0.239 Sun masses (95% 0.168-0.311); 251 Jupiter masses (176-326) | lower 95% bound above 0.08 |
| Middle-speed crossing vs mid-dip | 0.009 ± 0.011 orbit, speed falling (companion in front) | within 0.1 orbit |
| Extra scatter beyond Gaia's errors | 10.1 km/s (fitted; a hot, faint star for Gaia's spectrometer) | |
| Average speed | +10.0 ± 1.3 km/s | |

All three rules hold, so the verdict is "two stars". The next-strongest speed peaks (2.594, 3.600, 2.857 d) are the
yearly and Gaia-scanning echoes of the 3.0156-day one.

## Comparison with the outside write-up
The outside write-up (a published claude.ai page about this star, read 7 Dec 2026) gives K ±25.5 ± 2.1 km/s,
0.24 Sun masses (0.19-0.29), 83 usable speeds, a speed-only period of 3.01554 days and about 12 km/s extra scatter.
Ours agree within errors: K 25.8 ± 1.9, 0.24 (0.17-0.31; our range is wider because we allow a 20% error on the big
star's mass), 82 speeds (we also drop one Gaia-flagged outlier), 3.01558 days, 10 km/s. One difference: it dates the
speeds 2017-2022; the Gaia times in the file run from September 2014 to November 2019 (Gaia DR4's 66 months).

The write-up also explains why Gaia's dip (2.86%) is deeper than TESS's (2.21%, TTS-0224): light from neighbours
blends into TESS's large pixels (it quotes the TIC contamination ratio, 46%). We did not recompute that here: the
VizieR copy of TIC v8.2 does not carry the contamination ratio. It stays a likely reading, not a measured one.

## Curiosity follow-up
- **C-0012: explained.** TIC 99146025's 3.0153-day dip is an eclipsing pair: Gaia DR4's own speed measurements swing
  ±25.8 km/s on the same rhythm, in step with the eclipses, which needs a 0.24 Sun-mass red dwarf companion (95%
  0.17-0.31). Gaia's 28.09-day period for it was a false rhythm (TTS-0224). The pair is on no variable-star or
  eclipsing-pair list we read (TTS-0192). Nothing was sent to VSX or anyone outside the project.

## Not done
- No secondary-eclipse or dilution measurement here (see above).
- TRICERATOPS not run: the signal is ruled out as a planet.
