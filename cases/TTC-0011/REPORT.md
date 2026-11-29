# TOI-7900.01 (TIC 177037840): re-vetting an undecided NASA candidate

*Vetting of public data, 26 November 2026. Done by Claude (model `claude-opus-5-5`) for Derek Gathright, as part of a batch of 8 (see [the batch report](../../searches/TTS-0009/REPORT.md)). Nothing has been submitted anywhere.*

**Candidate, not settled. Not submitted anywhere.**

A NASA candidate about three times Earth's size that passes every light-curve test, but TESS's pixels are too blurry to say which star it is on.

NASA flagged a 0.05% dip every 11.24 days on a Sun-like star 387 parsecs away. Nobody had followed it up.

The dip looks right in every way we can test from the light curve. It is seen by two pipelines over 41 sectors,
odd and even dips match, there is no second eclipse, and the shape fits this star. Gaia's speed measurements rule
out a star orbiting the target. On the target it would be about 3 Earth radii.

What we can't settle is where it comes from. The real dip points at the target. But when we put a fake dip of the
same size on the target, the pixel test does not reliably find it there: the dip is too shallow for these blurry,
scattered-light-affected pixels. So that test counts as "not measured", not as a pass. Faint stars 19-68
arcseconds away would need 43-88% eclipses to cause it, which is unlikely but not impossible.

![summary figure](figures/TIC177037840_summary.png)

*The dip, the place half an orbit later, and which star dims.*

## Key numbers

| | Value | From |
|---|---|---|
| Period | 11.2432 days | [data/target.json](data/target.json) |
| Dip depth | 437 ± 48 ppm (TESS-SPOC); 530 ± 51 (QLP) | [data/basic.json](data/basic.json) |
| Star | Sun-like, 1.29 solar radii, 1.0 solar masses, 387 parsecs, Gaia G 12.1 | [data/star.json](data/star.json) |
| Size if on the target | 2.9 Earth radii (2.7-3.2) | [data/fit_tess-spoc.json](data/fit_tess-spoc.json) |
| Mass limit from Gaia speeds | under 63 Jupiter masses | [data/gaia.json](data/gaia.json) |
| TRICERATOPS FPP | mean 0.084 over 20 runs (range 0.077 to 0.090); NFPP 0.018 | [data/triceratops_20runs_2026-11-28.json](data/triceratops_20runs_2026-11-28.json) |

## The tests

The last column asks: would an eclipsing pair of stars (blended in, or bound to the target) also pass this test? Where the answer is yes, passing is no evidence against it.

| Test | Result | What we found | Would a false positive also pass? |
|---|---|---|---|
| known | info | TOI-7900.01 from MIT's faint-star search; no other TOI, NASA detection or variable star at a related period within 10 arcminutes; no papers. | n/a |
| second_pipeline | pass | TESS-SPOC (25 sectors) and QLP (41 sectors) both show it: 437 ± 48 and 530 ± 51 ppm. | yes: a binary's eclipse shows in every pipeline |
| odd_even | pass | Odd and even dips match within 1.3σ. | yes, if the two stars are alike or it is diluted |
| secondary | pass | No second eclipse: 26 ± 48 ppm at phase 0.5, nothing beyond noise elsewhere. | yes, if diluted or the companion is dark |
| density | pass | The dip's shape gives a star density of 1.6 g/cc (0.4-2.8), consistent with our 0.66 g/cc. | often: a diluted eclipse on a similar star fits too |
| pixels | unmeasured | The real dip fits best on the target, but a fake dip of the same size put on the target came back on a G 20.0 star 19" away (Δχ² 8.5). The test can't place a dip this shallow, so it is not counted. A fake dip on a neighbour 50" away did come back there. | no for a neighbour more than ~10" away; yes for one closer than the test can resolve |
| faint_neighbour | caveat | Stars not excluded by the pixels would need 43-88% eclipses; brighter neighbours 50-105" away are excluded. | no for the stars it covers; unresolved stars are not covered |
| companion | pass | Gaia's speed scatter (3.4 km/s) excludes a companion over 63 Jupiter masses on the target. A companion star of 0.3 solar masses or less hosting the dip makes the shape worse by Δχ² 25 or more; a bigger one still gives a body under 7 Earth radii. | no for the host masses tested; an unseen star outside that range would |
| second_vetter | pass | LEO-Vetter raises no flag. Fake odd/even, secondary and oversized signals were flagged; a fake V-shaped one this shallow was not. | yes: most blends pass light-curve vetters |
| fpp | caveat | TRICERATOPS FPP 0.084 as the mean of 20 runs on 28 Nov 2026 (range 0.077 to 0.090), NFPP 0.018; replaces three runs of 0.058-0.066 made with a deeper dip and binned data. Assumes the dip is real and a typical target. Validation lines: 0.015 and 0.001, and the pixel test it leans on is unmeasured here. | n/a: it weighs every scenario |

## Caveats

- The egg-shape test can't help at this period (11 days is too long for measurable stretching).
- No sectors newer than the discovery search yet, so no held-out test.

## What would settle it

- A seeing-limited ground-based light curve during a transit, to see which star dims.
- High-resolution imaging to look for a companion within 2 arcseconds.
- Nothing is submitted to ExoFOP without Derek's go-ahead.

## Lesson for the process

A pixel test is only as good as its fake-dip control. Here the control failed, so the test counts as unmeasured even though the real dip points at the target.

## Files

- `numbers.md`: every number above, recomputed from the raw output named next to it.
- `data/`: the raw outputs (JSON/CSV) of each test. Scripts: `searches/TTS-0009/scripts/`.

## Update, 27 Nov 2026: the last neighbour is excluded
**Status now: survives every vetting test (not validated).** With 33 sectors, the only star the pixels had not excluded was a G 20.0 star 19" away. In a calibrated test, three fake dips placed on that star scored −43.9 ± 6.4 and three on the target −2.3 ± 6.8; the real dip scores +7.9, eight scatters from the neighbour set. DECam's archive has 5 images of that star, none during a dip. Still needed: sharp imaging for a companion under 2". Details: [27 Nov report](../../searches/TTS-0029/REPORT.md).
