# TTS-0318: Hot-subdwarf waves, the five unmeasured stars and TIC 30989907's odd/even humps (Q-0129)

**Result: four of the five previously unmeasured stars show a steady wave in our own TESS-image light curves (TIC 220490049, 54514785, 93734046, and 455370684 at twice the earlier period); TIC 235160288 stays unmeasured (too weak). TIC 30989907's two humps per 0.1477-day orbit are clearly unequal in all 5 sectors, so it looks like a close binary (a lead, not a result). No planet candidate; this is a classification run.**

DIPLO 0.21.0 (newest official release on PyPI; its release commit could not be read because derek/diplo is unreadable on GitHub; installing it also upgraded the environment's other packages, see `provenance.json`). Light curves: our own TESScut photometry (`data/tesscut_lc/`, made 10 Dec 2026) for the five stars, QLP for TIC 30989907. Claim PR 824 for Q-0129 was left over from the 10 Dec pause; this run picked it up (TTS-0316 was reserved then; this run used TTS-0318, and TTS-0319 was reserved by mistake and is unused).

## Idea and prediction (written before the run)
Idea: the five waves TTS-0285 could not measure are real brightness waves of the stars, from a pulsation or a close companion. Prediction: at least 3 of the 5 show the wave at the earlier period in every sector they were seen, and TIC 30989907's odd and even humps agree if its true period is 0.07386 d, or differ if the orbit is 0.1477 d.

## Numbers
Per-sector fit near the earlier period (`scripts/s05_persector.py`, `data/persector.json`), amplitude in parts per thousand (ppt) compared with the same fit at 8 control periods that are not harmonics of the signal:

| TIC | wave seen at | size in each sector (ppt) | control size (ppt) | verdict |
|---|---|---|---|---|
| 220490049 | 0.06968 d | 17.5 to 19.2 (4 sectors) | 2.6 to 3.8 mean | steady, strong, not sinusoidal (a second hump of ~14 ppt) |
| 54514785 | 0.09836 d | 3.1 to 3.8 (3 sectors) | 0.4 to 0.6 | steady |
| 93734046 | 0.2534 d | 4.8 and 5.0 (2 sectors) | 0.8 and 1.8 | steady, but two similar neighbours (see below) |
| 455370684 | 1.68 d, twice the earlier 0.8441 d | 4.2 to 5.1 in 3 of 4 sectors; 0.8 in sector 38 | 0.8 to 1.6 | wave at twice the earlier period; one sector shows none |
| 235160288 | 0.0683 d | 0.7 to 0.8 (3 sectors) | 0.4 to 0.6 | too weak: **unmeasured**, not counted |

**TIC 30989907** (`scripts/s04_refine.py`): refining the period finely to 0.073875 d, the once-per-orbit term at 0.1477 d is **5.85 ppt**, against 0.2 to 0.4 ppt at six nearby control periods, and 4.7 to 10.3 ppt in each of the 5 sectors (11, 37, 64, 101, 102). Folded at 0.1477 d the humps peak near +11 and +3 ppt and dip to about -3 and -13 ppt: unequal. The star is isolated (no Gaia source within 63 arcsec brighter than 3 mag below it). The prediction of "equal humps" did not hold, so the 0.1477-day close-binary reading is supported.

Neighbours (`scripts/s06_neighbours.py`, Gaia DR3 via DIPLO's cone, `data/neighbours.txt`): TIC 220490049 and 54514785 have nothing within 3 mag inside 38 arcsec. TIC 93734046 has sources of G 14.4 and 15.4 at 37 to 38 arcsec and a G 11.75 one at 54 arcsec. TIC 455370684 has several within 1 to 2.5 mag at 22 to 30 arcsec. For those two a neighbour could carry the wave and **no pixel-level test was run**, so "on the target" is not shown.

## Not done
Pixel (difference-image) test for TIC 93734046 and 455370684; VSX/ZTF/sdB literature re-check of the five (so "unlisted" is not re-confirmed); a joint fit of the shape (reflection vs ellipsoidal vs pulsation). Not a planet search, so no TRICERATOPS.

## Hunch
Hunch: none this run.

## Suggested test improvements
Weakness: `searches/TTS-0285/scripts/classify.py` searches a fixed period grid (60,000 points, 0.5 to 33 per day) that is too coarse for 4 to 7 year spans. It missed the wave of TIC 54514785 (0.098 d) that the per-sector fit finds in all 3 sectors, and a fit at twice the period with a 5-digit period gave 0.45 ppt for TIC 30989907 where the finely refined period gives 5.85 ppt (TTS-0285's 4.62 ppt was not reproduced exactly; the conclusion is the same). Count: 1 of 6 stars missed outright (95% range 3 to 56%, tiny sample). Fix cost: refine around the peak or search per sector (done here, minutes). Sureness: likely. Seen once; this is a hunt-script issue, not a DIPLO gate.
