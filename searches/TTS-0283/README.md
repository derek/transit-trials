# TTS-0283: A stricter blending cut for the Swarm pairs' speed test (idea from Seth Ruble's check of SWM-009)

**Result: with only clean velocity visits kept, still none of the 50 Swarm groups is shown to be bound. 14 are not bound, 5 are unsettled and 31 are unmeasured. Taking this cut and the earlier TTS-0259 method together, 16 groups are not bound by at least one of them and 5 are unsettled in both (SWM-009, 017, 038, 039, 043).** All stay Unconfirmed signals.

The cut and the flag check are Seth Ruble's ideas, from his independent check of SWM-009: [rubleseth/gaia-dr4-quintuple-verification](https://github.com/rubleseth/gaia-dr4-quintuple-verification) (v2, commit f8c54a71). We read his report and script and wrote our own code; his code was not run.

## What was done
1. **Clean visits only.** A Gaia velocity visit is kept if its status word has the reblended (bit 55) and deblended (bit 56) bits clear, none of the ambiguity bits (2, 5, 8, 11, 20), and the neighbour sits more than 1.8 arcsec from the star across the scan direction. Scan angles come from Gaia DR4 epoch astrometry (ESA bulk files), matched by visit id, or from the neighbour's visit in the same scan.
2. **Same fit as TTS-0259** on the clean visits: each star's own speed with the seen companion orbits fitted out, then the 3D gap against the escape speed. No blending allowance is added, because the visits are the clean ones. Rules were written in `scripts/s02_strict.py` before the results were read.
3. **Motion-correction flag (bit 54).** For each pair, whether Gaia applied its motion correction to one star's visits and not the other's.

## Numbers
- 2,428 valid visits on 100 stars: 1,397 clean, 998 dropped for flags, 33 dropped because the neighbour lay along the scan. No visit lacked a scan angle.
- Strict cut: 0 bound, 14 not bound, 5 unsettled, 31 unmeasured (27 with too few clean visits on a star, 4 with no sideways numbers).
- Against TTS-0259 (all visits, blending allowance: 0 bound, 14 not bound, 14 unsettled, 22 unmeasured): 12 not bound in both; 2 unsettled groups become not bound (SWM-006, SWM-024); 2 not bound and 7 unsettled groups become unmeasured; 5 unsettled in both.
- **SWM-009** (the pair Ruble checked): 10 and 12 clean visits, line-of-sight gap 2.56 ± 0.80 km/s (TTS-0259: 2.74 ± 0.61; Ruble's strict cut: 2.64 ± 0.68 from 9 and 10 visits). Unsettled in all three.
- **Motion-correction flag:** it is all-or-nothing per star in this sample. 18 of 35 pairs with velocities on both stars have it on one star only, 17 have it the same on both, 15 are unmeasured. Among the 19 pairs the strict cut could grade, 9 are lopsided (7 not bound, 2 unsettled). Ruble estimates the effect at up to about 0.6 km/s for SWM-009; we have not measured it for the others, so a lopsided pair with a gap within about 1 km/s of its limit should be read as less certain.

## Grades
By the rule TTS-0259 used (a group that a speed test finds not bound is doubtful), two groups change grade: **SWM-006** (was "holds in the cheap tests") and **SWM-024** (was "not settled") are now doubtful. The catalogue stands at 11 that hold in the cheap tests, 22 doubtful, 17 not settled. Updated table: `data/swarm_catalog_v3.csv` (both speed-test verdicts, clean-visit counts, the motion-correction flag and the new grade).

## Limits
- The 1.8 arcsec across-scan limit was chosen by Ruble for a 3.45 arcsec pair; we applied it unchanged to pairs up to 30 arcsec apart. It removed only 33 visits, so the flags do most of the work.
- Clean flags do not prove a visit has no light from the neighbour.
- Fewer visits mean larger errors: the stricter cut measures fewer pairs (19 against 28).
- "Not bound" compares speeds with an escape speed from the sky-projected distance and Gaia's mass estimates; it is a test result, not a final word.

Scripts: `scripts/s01_scan.py` (scan angles and positions), `scripts/s02_strict.py` (cut, fit, flag check). Data: `data/scan/`, `data/positions.json`, `data/strict_recheck.json`. Sources: ESA Gaia DR4 bulk files (cdn.gea.esac.esa.int) and ESA Gaia TAP, 9 Dec 2026. Write-up by Claude (Fable 5.2).
