# TOI-7761.01 (TIC 45636452): re-vetting an undecided NASA candidate

*Desk analysis of public data, 26 November 2026. Done by Claude (model `claude-opus-5-5`) for Derek Gathright, as part of a batch of 8 (see [the batch report](../../searches/toi-revet-batch-2026-11-26/REPORT.md)). Nothing has been submitted anywhere.*

**Ruled out. An eclipsing pair of stars, not a planet. Not submitted anywhere.**

A NASA candidate that turns out to be a pair of stars. Gaia measured the star swinging back and forth on exactly the dip's 26.7-day period.

NASA flagged a 0.8% dip every 26.66 days on a Sun-like star 336 parsecs away. Nobody had followed it up.

The quickest test settled it. Gaia measured this star's speed about 20 times and published an orbit: the star swings
by ±35 km/s every 26.67 days. That matches the dip's period to 0.05%. A planet would move the star by well under
1 km/s. The unseen companion must weigh at least 0.6 solar masses, so this is a star that only grazes the target,
not a planet. The dip's shape agrees: it only fits as a glancing eclipse.

![summary figure](figures/TIC45636452_summary.png)

*The dip, the place half an orbit later, and which star dims.*

## Key numbers

| | Value | From |
|---|---|---|
| Period | 26.656 days (TOI); Gaia orbit 26.668 ± 0.013 days | [data/gaia.json](data/gaia.json) |
| Dip depth | 0.77% (7,668 ± 282 ppm, QLP) | [data/basic.json](data/basic.json) |
| Star | F/G-type, 1.17 solar radii, 336 parsecs, Gaia G 11.9 | [data/star.json](data/star.json) |
| Gaia orbit | swing ±34.7 km/s, eccentricity 0.50; companion at least 0.60 solar masses | [data/gaia.json](data/gaia.json) |
| Gaia speed scatter | 17.2 km/s (planets stay under 8.4) | [data/vgates.json](data/vgates.json) |

## The tests

The last column asks: would an eclipsing pair of stars (blended in, or bound to the target) also pass this test? Where the answer is yes, passing is no evidence against it.

| Test | Result | What we found | Would a false positive also pass? |
|---|---|---|---|
| known | info | TOI-7761.01 from MIT's faint-star search; no other TOI, NASA detection or variable star at a related period within 10 arcminutes; no papers. | n/a |
| companion | fail | Gaia DR3 lists a one-sided spectroscopic orbit with period 26.668 ± 0.013 days, the dip's period, and a ±34.7 km/s swing: the companion weighs at least 0.60 solar masses. Gaia's speed scatter (17.2 km/s) also fails the validated 8.4 km/s cut. | no for the host masses tested; an unseen star outside that range would |
| density | fail | The dip only fits as a grazing eclipse; the fitted star density (9.4 g/cc) is ten times our measured 0.95 g/cc. | often: a diluted eclipse on a similar star fits too |
| pixels | pass | The dip is on the target: every other Gaia star fits worse by Δχ² 94 or more; fake dips on the target and on the bright neighbour 32" away come back where they were put. | no for a neighbour more than ~10" away; yes for one closer than the test can resolve |
| odd_even | pass | Odd and even dips match within 1.1σ (7,408 vs 7,993 ppm). | yes, if the two stars are alike or it is diluted |
| secondary | pass | No second eclipse at phase 0.5 (−41 ± 276 ppm). A grazing eclipse of an eccentric orbit need not show one. | yes, if diluted or the companion is dark |
| second_vetter | pass | LEO-Vetter raises no flag. It cannot see the Gaia orbit, which is why we check Gaia first. | yes: most blends pass light-curve vetters |

## Caveats

- The ESA Gaia archive was offline; Gaia DR3 was read from the ARI Heidelberg mirror.

## Lesson for the process

Check Gaia's published orbits first: one query ruled out a candidate that passed every light-curve test, including an independent vetting tool.

## Files

- `numbers.md`: every number above, recomputed from the raw output named next to it.
- `data/`: the raw outputs (JSON/CSV) of each test. Scripts: `searches/toi-revet-batch-2026-11-26/scripts/`.
