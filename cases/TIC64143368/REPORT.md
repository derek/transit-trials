# TIC 64143368 (Gaia DR3 5610556224480072448): new eclipsing binary

**Status: survives, with one caveat (a possible very close companion). Not yet reported anywhere** (VSX draft in `../../searches/eb-search-2026-11-24/VSX_submission_drafts.md`).

## What it is
Two stars a little hotter than the Sun (about 6,170 K and 5,850 K) orbiting every **6.620050 days** in a slightly oval orbit (e ≈ 0.04), about 1,470 light-years away (451 pc). The orbit is seen almost edge-on (88.5°), so the eclipses are deep: about 0.5 magnitude once the light of neighbouring stars is removed. Because the orbit is oval, the second eclipse comes at phase 0.525 instead of 0.5.

## How it was found (24 Nov 2026)
Same TESS search as TIC 53820968 ([`searches/eb-search-2026-11-24/`](../../searches/eb-search-2026-11-24/)). The signal first showed up in the light curve of a brighter neighbour, TIC 64143376 (22" away, 1.8 mag brighter in TESS), and was traced to this star with pixel images. This star has no NASA light curve of its own; its photometry comes from TESS image cut-outs.

## How we tried to kill it
| Test | Result |
|---|---|
| Already known? (VSX, SIMBAD, VizieR, ADS, TOI list) | No. Only in the unvetted Kostov+2025 ML list, without a period |
| Odd/even, secondary eclipse, out-of-sample prediction | Pass |
| Independent ground data | ASAS-3 V (2000-09) sees the 0.5 mag eclipses on the same ephemeris |
| On the right star? Joint pixel fit, 7 sectors (26 Nov) | The target loses 1,200-1,700 units of light during eclipse; the bright neighbour TIC 64143376 loses none. Any culprit must be ≤0.9 mag fainter than the target, and only 2 Gaia stars within 100" are that bright; both rejected |
| Eclipse shape vs Gaia/2MASS stars (26 Nov) | Consistent: predicted 3.2 solar luminosities vs 3.3 measured |

## Caveats
- The free-position centroid sits about 4" south of the target, pulled towards a very bright hot star 35" away. That star takes only a small share in the joint fit, so we read this as a modelling imperfection. **Settled 26 Nov 2026:** ZTF, which separates the three stars, shows 0.44 mag primary eclipses on this star itself ([adversarial pass](../../searches/adversarial-pass-2026-11-26/REPORT.md)).
- Gaia saw a double image of this star in 34% of its scans (RUWE 1.46). There may be a companion closer than ~1". If so, either star of that close pair could be the eclipsing one.

## Files
`figures/ebfit_64143368.png`, `figures/TIC64143368_VSX_phaseplot.png`, `figures/TIC64143368_finding_chart.png`. Re-test: [`searches/stellar-retest-2026-11-26/REPORT.md`](../../searches/stellar-retest-2026-11-26/REPORT.md).
