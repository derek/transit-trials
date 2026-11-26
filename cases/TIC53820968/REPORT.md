# TIC 53820968 (TYC 6534-2034-1): new eclipsing binary

**Status: survives every test so far. Not yet reported anywhere** (a VSX submission is drafted for Derek; see `../../searches/eb-search-2026-11-24/VSX_submission_drafts.md`).

## What it is
Two Sun-like stars (about 5,950 K and 5,630 K) orbiting each other every **4.992027 days**, about 1,600 light-years away (495 pc). From Earth their orbit is tilted so they only just graze each other, so each eclipse dims the pair by about 4%. Starspots also make the light wobble by ~3% as the stars rotate.

## How it was found (24 Nov 2026)
A search of 2,255 stars in TESS full-frame images (sectors 33-34) around RA 105°, Dec −30°. Code and data: [`searches/eb-search-2026-11-24/`](../../searches/eb-search-2026-11-24/).

## How we tried to kill it
| Test | Result |
|---|---|
| Already known? (VSX, SIMBAD, VizieR, ADS, TOI list, 24 and 26 Nov) | No. Only in an unvetted machine-learning list of ~870,000 TESS candidates (Kostov+2025), without a period |
| Odd/even eclipses equal, real secondary eclipse | Yes |
| Predicts the future: ephemeris from 2020-21 data predicts 2019, 2023, 2025, 2026 eclipses | Yes, all found |
| On the right star? Difference images in 8 sectors (26 Nov) | Light lost 0.8 ± 0.1" from the target. Any culprit must be ≤3.5 mag fainter than the target; all 6 Gaia stars that bright within 100" are rejected |
| NASA's own pipeline | It flagged this signal on the bright neighbour TIC 53820984 (62" away), and its own centroid test put the source 61.7 ± 2.5" from that neighbour, i.e. on our star |
| Eclipse shape vs the stars Gaia and 2MASS describe (26 Nov) | Consistent: sizes from the eclipse fit predict 2.5 (1.9-2.8) solar luminosities, Gaia measures 2.9 |
| Hidden third star? (eclipse timing 2021-26) | Timing flat to ~0.5 min; none |

## Caveats
- The eclipses are grazing, so the two stars' individual sizes are uncertain. Their combined size is well measured.
- ASAS-3 ground data (2000-09) are too noisy to see a 4% dip: no contradiction, no independent confirmation.

## Files
`figures/ebfit_53820968.png` (eclipse fit), `figures/TIC53820968_VSX_phaseplot.png`, `figures/TIC53820968_finding_chart.png`. Re-test details: [`searches/stellar-retest-2026-11-26/REPORT.md`](../../searches/stellar-retest-2026-11-26/REPORT.md).
