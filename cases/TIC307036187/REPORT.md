# TOI-7555.01 (TIC 307036187): re-vetting an undecided NASA candidate

*Desk analysis of public data, 26 November 2026. Done by Claude (model `claude-opus-5-5`) for Derek Gathright, as part of a batch of 8 (see [the batch report](../../searches/toi-revet-batch-2026-11-26/REPORT.md)). Nothing has been submitted anywhere.*

**Ruled out. The dip is on a faint neighbouring star. Not submitted anywhere.**

A NASA candidate whose dip comes from a faint star 12 arcseconds away, not from the target.

NASA flagged a 0.1% dip every 2.84 days on a slightly evolved Sun-like star 640 parsecs away. The dip itself looks
like a planet's: no odd/even difference, no second eclipse, the right shape for the star.

The pixels say otherwise. When we fit every nearby star as the source of the missing light, a faint star (Gaia G 17.9)
12 arcseconds east-south-east fits best, and the target is worse by Δχ² 22. The signal is spread over many sectors,
not one bad one. A fake dip we put on the target comes back on the target, so the test can tell them apart. That
faint star would have to dim by about 10%, which is an ordinary eclipsing binary.

![summary figure](figures/TIC307036187_summary.png)

*The dip, the place half an orbit later, and which star dims: the red star (target) is not the best source.*

## Key numbers

| | Value | From |
|---|---|---|
| Period | 2.8405 days | [data/target.json](data/target.json) |
| Dip depth | 0.10% (957 ± 55 ppm, TESS-SPOC) | [data/basic.json](data/basic.json) |
| Star | G-type subgiant, 1.76 solar radii, 642 parsecs, Gaia G 12.9 | [data/star.json](data/star.json) |
| Best source | Gaia DR3 5221291067715631488, G 17.9, 12.2" away; target worse by Δχ² 21.8 | [data/host3_none.json](data/host3_none.json) |
| Eclipse that star would need | about 10% | [data/nbr_feasibility.json](data/nbr_feasibility.json) |

## The tests

The last column asks: would an eclipsing pair of stars (blended in, or bound to the target) also pass this test? Where the answer is yes, passing is no evidence against it.

| Test | Result | What we found | Would a false positive also pass? |
|---|---|---|---|
| known | info | TOI-7555.01 from MIT's faint-star search; no other TOI, NASA detection or variable star at a related period within 10 arcminutes; no papers. | n/a |
| pixels | fail | A G 17.9 star 12.2" away fits the missing light best; the target is worse by Δχ² 21.8, with the signal spread over the 12 sectors (no sector gives more than a fifth of it). Control: a fake dip on the target comes back on the target (next best star worse by Δχ² 31). | no for a neighbour more than ~10" away; yes for one closer than the test can resolve |
| faint_neighbour | fail | That star is bright enough: it would need a 10% eclipse, typical of an eclipsing binary. | no for the stars it covers; unresolved stars are not covered |
| odd_even | pass | Odd and even dips match (929 vs 989 ppm, 0.5σ). | yes, if the two stars are alike or it is diluted |
| secondary | pass | No second eclipse (61 ± 54 ppm at phase 0.5). A diluted background binary would not show one. | yes, if diluted or the companion is dark |
| density | pass | The TESS-SPOC fit gives a star density of 0.68 g/cc (0.24-1.0) against our 0.35: consistent, so the shape alone could not catch it. | often: a diluted eclipse on a similar star fits too |
| second_vetter | pass | LEO-Vetter raises no flag on either pipeline or on held-out sectors. | yes: most blends pass light-curve vetters |

## Lesson for the process

A dip that passes every light-curve test can still be on the wrong star; the pixel test, with its fake-dip control, is what caught it.

## Files

- `numbers.md`: every number above, recomputed from the raw output named next to it.
- `data/`: the raw outputs (JSON/CSV) of each test. Scripts: `searches/toi-revet-batch-2026-11-26/scripts/`.
