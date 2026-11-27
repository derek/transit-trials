# TOI-7673.01 (TIC 25154148): re-vetting an undecided NASA candidate

*Desk analysis of public data, 26 November 2026. Done by Claude (model `claude-opus-5-5`) for Derek Gathright, as part of a batch of 8 (see [the batch report](../../searches/toi-revet-batch-2026-11-26/REPORT.md)). Nothing has been submitted anywhere.*

**Candidate, not settled. Not submitted anywhere.**

A long, 14-hour dip every 27.5 days on a giant star. Its shape says it is on a big star, which points to the target, but our pixel test can't confirm that.

NASA flagged a dip every 27.48 days on a giant star (3.1 times the Sun's size) 620 parsecs away. Nobody had followed it up.
We measure the dip at 0.14%, nearly three times the catalogue's 0.05%, consistently across 42 sectors and in
newer data the discovery search never used.

Each dip lasts 14 hours. That length is the strongest clue: it needs a big, low-density star. A small companion of the
target, or the faint Sun-like star 14 arcseconds away, would give a much shorter dip. Gaia's speed measurements rule
out a star orbiting the target, and TRICERATOPS finds almost no room for a false positive. On the target it would be
about 13 Earth radii, Jupiter-sized.

Two things keep it unsettled. Our pixel test fails its own check here: a fake dip put on the target isn't found
again, so it can't say which star dims (with all sectors it even leans to the 14" star, all because of one odd
sector). And there is a hint of a second, shallow dip just after half an orbit (4.1σ), which a planet shouldn't
cause.

![summary figure](figures/TIC25154148_summary.png)

*The dip, the place half an orbit later, and which star dims. The pixel panel uses all sectors; without sector 66 the target is the best source.*

## Key numbers

| | Value | From |
|---|---|---|
| Period | 27.484 days | [data/target.json](data/target.json) |
| Dip depth | 1,442 ± 118 ppm (0.14%, QLP); catalogue 534 ppm | [data/basic.json](data/basic.json) |
| Dip length | 14.1 hours | [data/fit_qlp.json](data/fit_qlp.json) |
| Star | K-type giant, 3.13 solar radii, about 1.7 solar masses, 622 parsecs, Gaia G 11.9 | [data/star.json](data/star.json) |
| Size if on the target | 13.0 Earth radii (12.4-13.6) | [data/fit_qlp.json](data/fit_qlp.json) |
| Host density the shape allows | 0.016-0.10 g/cc (the target: 0.075; a Sun-like star: about 1.4) | [data/hosts_qlp.json](data/hosts_qlp.json) |
| TRICERATOPS FPP | under 0.0001 over three runs | [data/fpp_adjusted.json](data/fpp_adjusted.json) |

## The tests

The last column asks: would an eclipsing pair of stars (blended in, or bound to the target) also pass this test? Where the answer is yes, passing is no evidence against it.

| Test | Result | What we found | Would a false positive also pass? |
|---|---|---|---|
| known | info | TOI-7673.01 from MIT's faint-star search; no other TOI, NASA detection or variable star at a related period within 10 arcminutes; no papers. | n/a |
| holdout | pass | Sectors newer than the discovery search show 1,312 ± 87 ppm over 3 transits (1.1σ from the rest). | yes: a binary keeps time too |
| odd_even | pass | Odd and even dips match: 1,383 vs 1,485 ppm. | yes, if the two stars are alike or it is diluted |
| secondary | caveat | 167 ± 59 ppm at phase 0.5 (2.8σ), and 244 ppm at phase 0.56 (4.1σ, above the 3.5σ that 99% of noise-only scans reach). A planet this far out shouldn't show one; a companion star on the target is ruled out by Gaia, so this may be the giant's own flicker. | yes, if diluted or the companion is dark |
| density | pass | The shape gives a star density of 0.047 g/cc (0.026-0.082), consistent with our 0.075 for this giant. | often: a diluted eclipse on a similar star fits too |
| pixels | unmeasured | With all 10 sectors the best source is a G 16.9 star 14" away (target worse by Δχ² 33), but most of the dip's pixel signal (71 of 131) comes from one sector, 66; without it the target is best by Δχ² 21. A fake dip on the target is not found again, so the test can't place this dip and is not counted. | no for a neighbour more than ~10" away; yes for one closer than the test can resolve |
| faint_neighbour | caveat | The G 16.9 star 14" away is a Sun-like dwarf (Gaia: 1,800 parsecs, absolute G 5.6), far too dense for a 14-hour dip, which needs a host under 0.10 g/cc. Of the brighter neighbours, the G 13.4 star 60" away is excluded by its own light curve; a G 14.3 star 68" away (needs a 1.2% eclipse) has no light curve to check. | no for the stars it covers; unresolved stars are not covered |
| companion | pass | Gaia's speed scatter (2.3 km/s) excludes a companion over 86 Jupiter masses on the target. A companion star of 0.1-1.2 solar masses hosting the dip makes the shape worse by Δχ² 770 or more. | no for the host masses tested; an unseen star outside that range would |
| second_vetter | pass | LEO-Vetter raises no flag on all data; the 3 newest transits alone are too few to judge. | yes: most blends pass light-curve vetters |
| fpp | pass | TRICERATOPS FPP under 0.0001 over three runs. It leans on the pixel test, which is unmeasured here, so this is not validation. | n/a: it weighs every scenario |

## Caveats

- Our depth is 2.7 times the catalogue's; we can't tell why from the public data.
- The 14-hour argument assumes a roughly circular orbit; a very eccentric orbit could stretch a dip on a smaller star.
- Giant stars flicker (granulation), which can mimic a shallow second dip.

## What would settle it

- A ground-based light curve during a 14-hour transit (hard: it needs a long night or two sites), or high-resolution imaging, to confirm the target dims.
- Spectra to measure the companion's mass.
- Nothing is submitted to ExoFOP without Derek's go-ahead.

## Lesson for the process

A dip's length can rule out a neighbour the pixels can't: a 14-hour dip at a 27-day period needs a big, low-density star.

## Files

- `numbers.md`: every number above, recomputed from the raw output named next to it.
- `data/`: the raw outputs (JSON/CSV) of each test. Scripts: `searches/toi-revet-batch-2026-11-26/scripts/`.

## Update, 27 Nov 2026
Unchanged. With 23 usable sectors and fake dips on both the target and the 14" star, the two sets of fakes look the same, so these pixels can't tell the two apart at all. The dip's 14-hour length remains the main argument for the giant target. Details: [27 Nov report](../../searches/settle-leads-2026-11-27/REPORT.md).
