# TOI-7737.01 (TIC 238334463): re-vetting an undecided NASA candidate

*Desk analysis of public data, 26 November 2026. Done by Claude (model `claude-opus-5-5`) for Derek Gathright, as part of a batch of 8 (see [the batch report](../../searches/toi-revet-batch-2026-11-26/REPORT.md)). Nothing has been submitted anywhere.*

**Candidate, not settled. Not submitted anywhere.**

A NASA candidate on a large, hot star. The dip is on the target, but at 17-18 Earth radii it would be at the very top of planet sizes, and a companion star isn't ruled out.

NASA flagged a 0.26% dip every 6.17 days on a hot F-type star that has swollen to 3.3 times the Sun's size,
about 1,550 parsecs away. Nobody had followed it up.

The dip is on the target. The pixels exclude every neighbour that could be bright enough, and its shape needs a
large, low-density star like this one: no small companion star could host it. But the body would be about 17-18
Earth radii (1.6 Jupiters), at the top of what planets reach, and the path is close to grazing, so a small star
passing in front isn't ruled out. This star is too distant and hot for Gaia's speed tests, and the orbit is too
long for tidal stretching to show. TRICERATOPS gives a 24-67% chance of a false positive, unstable between runs.

![summary figure](figures/TIC238334463_summary.png)

*The dip, the place half an orbit later, and which star dims.*

## Key numbers

| | Value | From |
|---|---|---|
| Period | 6.1682 days | [data/target.json](data/target.json) |
| Dip depth | 2,556 ± 207 ppm (0.26%, QLP) | [data/basic.json](data/basic.json) |
| Star | F-type subgiant, 3.34 solar radii, about 2.4 solar masses, 1,555 parsecs, Gaia G 12.7 | [data/star.json](data/star.json) |
| Size if on the target | 18 Earth radii (17-32), about 1.6 Jupiters; path near grazing (b 0.88) | [data/fit_qlp.json](data/fit_qlp.json) |
| TRICERATOPS FPP | 0.38-0.71 raw; 0.24-0.67 after removing the nearby-star scenarios the pixels exclude | [data/fpp_adjusted.json](data/fpp_adjusted.json) |

## The tests

The last column asks: would an eclipsing pair of stars (blended in, or bound to the target) also pass this test? Where the answer is yes, passing is no evidence against it.

| Test | Result | What we found | Would a false positive also pass? |
|---|---|---|---|
| known | info | TOI-7737.01 from MIT's faint-star search; no other TOI or NASA detection; no papers. A rotating variable star 238" away (ASASSN-V J080212.26-491616.5) has nearly the same period (6.1701 days, 0.03% off), a coincidence we can't explain, though it is far outside the pixels we use. | n/a |
| odd_even | pass | Odd and even dips match within 1.1σ (2,759 vs 2,307 ppm). | yes, if the two stars are alike or it is diluted |
| secondary | pass | No second eclipse: −283 ± 160 ppm at phase 0.5, nothing beyond noise elsewhere. | yes, if diluted or the companion is dark |
| density | caveat | The shape gives a star density of 0.022 g/cc (0.005-0.08) against our 0.091: a 1.2σ tension, with a path close to grazing. | often: a diluted eclipse on a similar star fits too |
| pixels | pass | Over 8 sectors the target and a G 20.1 star 7.4" away fit about equally (Δχ² 5.4), but that star would need a 220% eclipse, which is impossible; every other star is excluded, including the bright G 12.4 neighbour 28" away (Δχ² 118). Fake dips on the target and on that neighbour come back where they were put. | no for a neighbour more than ~10" away; yes for one closer than the test can resolve |
| faint_neighbour | pass | Every Gaia star bright enough to cause the dip is excluded by the pixels. | no for the stars it covers; unresolved stars are not covered |
| companion | pass | RUWE 0.92 is ordinary. A companion star of 0.1-1.2 solar masses hosting the dip makes the shape worse by Δχ² 113 or more: the host has to be a large, low-density star. | no for the host masses tested; an unseen star outside that range would |
| ellipsoidal | unmeasured | Not sensitive at this period: −192 ± 150 ppm, which only excludes companions over about 170 Jupiter masses. | no for a star orbiting the target itself; yes for a blend |
| second_vetter | pass | LEO-Vetter raises no flag. | yes: most blends pass light-curve vetters |
| fpp | fail | TRICERATOPS FPP 0.38-0.71 over three runs (0.24-0.67 after removing nearby-star scenarios), mostly an eclipsing star on the target. Validation needs under 0.015. | n/a: it weighs every scenario |

## Caveats

- Only 8 sectors of QLP data and no TESS-SPOC light curve, so no held-out test and no second pipeline.
- Gaia did not measure this star's speed precisely enough for the speed tests.

## What would settle it

- Two or three spectra: a small star in front would move the target by tens of km/s, a planet by about 0.1 km/s.
- Nothing is submitted to ExoFOP without Derek's go-ahead.

## Files

- `numbers.md`: every number above, recomputed from the raw output named next to it.
- `data/`: the raw outputs (JSON/CSV) of each test. Scripts: `searches/toi-revet-batch-2026-11-26/scripts/`.

## Update, 27 Nov 2026
Unchanged. No new TESS sectors exist. The variable star 238" away with nearly the same period is 11 pixels off and 1.5 magnitudes fainter, so it can't add light to the target. Only radial velocities can tell a planet from a small star here. Details: [27 Nov report](../../searches/settle-leads-2026-11-27/REPORT.md).
