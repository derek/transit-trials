# TOI-7766.01 (TIC 384482338): re-vetting an undecided NASA candidate

*Vetting of public data, 26 November 2026. Done by Claude (model `claude-opus-5-5`) for Derek Gathright, as part of a batch of 8 (see [the batch report](../../searches/TTS-0009/REPORT.md)). Nothing has been submitted anywhere.*

**Candidate. Survives every vetting test. Not confirmed, not submitted anywhere.**

A NASA candidate that looks like a giant planet on a 3.7-day orbit around an ageing Sun-like star. It survives every vetting test we have.

NASA flagged a 0.3% dip every 3.67 days on a Sun-like star that has started to swell (2.3 times the Sun's size), 870 parsecs away.
Nobody had followed it up.

It passes every test we ran. The dip comes from the target, not from any of its neighbours. Its shape matches this
large star, crossing near the middle, and fits no smaller companion star. The star shows no tidal stretching, so
anything orbiting it weighs less than about 30 Jupiter masses: not a star, though a brown dwarf is still possible. On the target, the body is about 14 Earth
radii, a little larger than Jupiter.

TRICERATOPS gives a 22% chance it is something else (mean of 20 runs on 28 Nov 2026); about 17 points of that are the dip being on a neighbouring star, which our pixel test excludes. What is left (about 5%)
is mainly "a planet around an unseen companion star". Two or three spectra would measure its mass and settle
planet against brown dwarf.

![summary figure](figures/TIC384482338_summary.png)

*The dip, the place half an orbit later, and which star dims.*

## Key numbers

| | Value | From |
|---|---|---|
| Period | 3.6727 days | [data/target.json](data/target.json) |
| Dip depth | 3,421 ± 223 ppm (0.34%, QLP) | [data/basic.json](data/basic.json) |
| Star | Sun-like star starting to swell: 2.34 solar radii, about 1.6 solar masses, 874 parsecs, Gaia G 12.9 | [data/star.json](data/star.json) |
| Size if on the target | 13.9 Earth radii (13.5-14.2), about 1.2 Jupiters | [data/fit_qlp.json](data/fit_qlp.json) |
| Mass limit (no tidal stretching) | under about 30 Jupiter masses | [data/ellip_qlp_inj0.json](data/ellip_qlp_inj0.json) |
| TRICERATOPS FPP | mean 0.223 over 20 runs (range 0.214 to 0.231); NFPP 0.17 | [data/triceratops_20runs_2026-11-28.json](data/triceratops_20runs_2026-11-28.json) |

## The tests

The last column asks: would an eclipsing pair of stars (blended in, or bound to the target) also pass this test? Where the answer is yes, passing is no evidence against it.

| Test | Result | What we found | Would a false positive also pass? |
|---|---|---|---|
| known | info | TOI-7766.01 from MIT's faint-star search; no other TOI, NASA detection or variable star at a related period within 10 arcminutes; no papers. | n/a |
| odd_even | pass | Odd and even dips match: 3,426 vs 3,407 ppm. | yes, if the two stars are alike or it is diluted |
| secondary | pass | No second eclipse: −9 ± 125 ppm at phase 0.5, nothing beyond noise elsewhere. | yes, if diluted or the companion is dark |
| density | pass | The dip's shape gives a star density of 0.19 g/cc (0.13-0.22), matching our 0.18 g/cc; the path crosses near the middle (b 0.3). | often: a diluted eclipse on a similar star fits too |
| pixels | pass | The target fits the missing light best over 7 sectors; the next star (G 18.2, 10" away) is worse by Δχ² 52. Fake dips on the target and on a neighbour 52" away come back where they were put. | no for a neighbour more than ~10" away; yes for one closer than the test can resolve |
| faint_neighbour | pass | Every Gaia star bright enough to cause the dip is excluded by the pixels; the six brightest also by their own light curves. | no for the stars it covers; unresolved stars are not covered |
| companion | pass | RUWE 1.05 is ordinary (57th percentile). A companion star of 0.1-1.2 solar masses hosting the dip makes the shape fit worse by Δχ² 228 or more: the host must be a large, low-density star like the target. | no for the host masses tested; an unseen star outside that range would |
| ellipsoidal | caveat | No tidal stretching: 47 ± 40 ppm, so anything orbiting the target is under about 30 Jupiter masses. That rules out a star (a small one would give thousands of ppm) but not a brown dwarf. A fake 300 ppm signal came back at 341. | no for a star orbiting the target itself; yes for a blend |
| second_vetter | pass | LEO-Vetter raises no flag. Fake odd/even, secondary, V-shaped and oversized signals were all flagged. | yes: most blends pass light-curve vetters |
| fpp | caveat | TRICERATOPS FPP 0.223 as the mean of 20 runs on 28 Nov 2026 (range 0.214 to 0.231), NFPP 0.17; about 0.055 without the nearby-star part, which our pixels exclude. Replaces three runs of 0.20-0.27. Assumes the dip is real and a typical target. Validation lines: 0.015 and 0.001. | n/a: it weighs every scenario |

## Caveats

- Only 8 sectors of QLP data and no TESS-SPOC light curve, so no held-out test and no second pipeline.
- The mass limit (about 30 Jupiter masses) does not separate a giant planet from a brown dwarf.
- Gaia did not measure this star's speed precisely enough for the speed tests.

## What would settle it

- Two or three spectra: a Jupiter-mass planet moves the star by about 0.1 km/s, a brown dwarf by 1-3 km/s.
- High-resolution imaging to look for a companion within 2 arcseconds.
- Nothing is submitted to ExoFOP without Derek's go-ahead.

## Files

- `numbers.md`: every number above, recomputed from the raw output named next to it.
- `data/`: the raw outputs (JSON/CSV) of each test. Scripts: `searches/TTS-0009/scripts/`.
