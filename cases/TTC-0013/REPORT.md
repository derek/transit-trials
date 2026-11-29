# TOI-7552.01 (TIC 235057120): re-vetting an undecided NASA candidate

*Vetting of public data, 26 November 2026. Done by Claude (model `claude-opus-5-5`) for Derek Gathright, as part of a batch of 8 (see [the batch report](../../searches/TTS-0009/REPORT.md)). Nothing has been submitted anywhere.*

**Candidate. Survives every vetting test. Not confirmed, not submitted anywhere.**

A NASA candidate about 1.6 times Earth's size around a nearby orange dwarf star. It survives every vetting test we have.

NASA flagged a 0.06% dip every 13.17 days on an orange (K-type) dwarf star only 116 parsecs away. Nobody had followed it up.

It passes every test we ran. The dip comes from the target's direction, keeps time and depth in data the
discovery search never used, and has exactly the shape expected for this star. Gaia's speed measurements rule out a
star orbiting the target. On the target, the body is about 1.6 to 1.8 times Earth's size. A small companion star
hosting the dip would make the shape wrong, and a larger one would still leave a planet-sized body.

TRICERATOPS gives about an 8% chance it is something else (mean of 20 runs on 28 Nov 2026, range 7.1-8.3%), mostly because it can't rule out an unseen companion
star. Validation needs under 1.5%. A sharp telescope image and one ground-based light curve could get it there.

![summary figure](figures/TIC235057120_summary.png)

*The dip, the place half an orbit later, and which star dims.*

## Key numbers

| | Value | From |
|---|---|---|
| Period | 13.1743 days | [data/target.json](data/target.json) |
| Dip depth | 585 ± 54 ppm (0.06%, TESS-SPOC) | [data/basic.json](data/basic.json) |
| Star | K-type dwarf, 0.70 solar radii, 0.81 solar masses, 116 parsecs, Gaia G 11.7 | [data/star.json](data/star.json) |
| Size if on the target | 1.64 Earth radii (1.57-1.75); 1.82 from the QLP light curve | [data/fit_tess-spoc.json](data/fit_tess-spoc.json) |
| Mass limit from Gaia speeds | under 43 Jupiter masses | [data/gaia.json](data/gaia.json) |
| TRICERATOPS FPP | mean 0.079 over 20 runs (range 0.071 to 0.083); NFPP 0.0098 | [data/triceratops_20runs_2026-11-28.json](data/triceratops_20runs_2026-11-28.json) |

## The tests

The last column asks: would an eclipsing pair of stars (blended in, or bound to the target) also pass this test? Where the answer is yes, passing is no evidence against it.

| Test | Result | What we found | Would a false positive also pass? |
|---|---|---|---|
| known | info | TOI-7552.01 from MIT's faint-star search; no other TOI, NASA detection or variable star at a related period within 10 arcminutes; no papers. Our own K-dwarf search had flagged this star at half the period; that period is ruled out (no dip at phase 0.5). | n/a |
| second_pipeline | pass | TESS-SPOC (20 sectors) and QLP (26 sectors) both show it: 585 ± 54 and 736 ± 65 ppm. | yes: a binary's eclipse shows in every pipeline |
| holdout | pass | Sectors newer than the discovery search show 862 ± 197 ppm at the predicted times (1.0σ from the rest). | yes: a binary keeps time too |
| odd_even | pass | Odd and even dips match (0.1σ). | yes, if the two stars are alike or it is diluted |
| secondary | pass | No second eclipse: 57 ± 57 ppm at phase 0.5, and nothing beyond noise anywhere from phase 0.1 to 0.9. | yes, if diluted or the companion is dark |
| density | pass | The dip's shape gives a star density of 2.6 g/cc (1.3-3.5), matching our 3.4 g/cc for this K dwarf; the path crosses near the middle (b 0.4). | often: a diluted eclipse on a similar star fits too |
| pixels | pass | The target fits the missing light best (next star worse by Δχ² 4.9 in the real data). Fake dips put on the target and on a neighbour 44" away come back where they were put. | no for a neighbour more than ~10" away; yes for one closer than the test can resolve |
| faint_neighbour | caveat | The bright neighbour 44" away is excluded by its own light curve (−42 ± 134 ppm where 1,784 would be needed). A G 15.9 star 60" away is not excluded: it would need a 2.6% eclipse. | no for the stars it covers; unresolved stars are not covered |
| companion | pass | Gaia's speed scatter (2.2 km/s) excludes a companion over 43 Jupiter masses on the target. A companion star of 0.5 solar masses or less hosting the dip makes the shape fit worse by Δχ² 21 or more; a bigger one still gives a body under 3 Earth radii. | no for the host masses tested; an unseen star outside that range would |
| second_vetter | pass | LEO-Vetter raises no flag on either pipeline. The held-out sectors alone are flagged as too few transits to judge (11 transits, signal-to-noise 9). | yes: most blends pass light-curve vetters |
| fpp | caveat | TRICERATOPS FPP 0.079 as the mean of 20 runs (range 0.071 to 0.083), NFPP 0.0098; replaces three runs of 0.070-0.085. Assumes the dip is real and a typical target. Validation lines: 0.015 and 0.001. | n/a: it weighs every scenario |

## Caveats

- The pixel test can't fully separate the target from a G 15.9 star 60 arcseconds away; a ground-based light curve would.
- Small dip, faint signal per transit: each transit alone is below the noise.

## What would settle it

- A seeing-limited ground-based light curve during a transit, to check the stars 40-90 arcseconds away.
- High-resolution imaging to look for a companion within 2 arcseconds; with it, TRICERATOPS could reach the validation line.
- Nothing is submitted to ExoFOP without Derek's go-ahead.

## Lesson for the process

A candidate our own search had at the wrong (half) period: the phase-0.5 check settles which period is real.

## Files

- `numbers.md`: every number above, recomputed from the raw output named next to it.
- `data/`: the raw outputs (JSON/CSV) of each test. Scripts: `searches/TTS-0009/scripts/`.
