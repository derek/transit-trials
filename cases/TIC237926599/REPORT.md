# TOI-7879.01 (TIC 237926599): re-vetting an undecided NASA candidate

*Desk analysis of public data, 26 November 2026. Done by Claude (model `claude-opus-5-5`) for Derek Gathright, as part of a batch of 8 (see [the batch report](../../searches/toi-revet-batch-2026-11-26/REPORT.md)). Nothing has been submitted anywhere.*

**Candidate, not settled. Not submitted anywhere.**

A NASA candidate about five times Earth's size, but a faint star 8 arcseconds away could be the one dimming.

NASA flagged a 0.16% dip every 11.18 days on a Sun-like star 515 parsecs away. Nobody had followed it up.

The light curve passes: two pipelines see it, odd and even dips match, and there is no second eclipse. The
TESS-SPOC light curve gives about 4.6 Earth radii with a shape that fits the star, though the QLP light curve
prefers a grazing path, so the shape isn't firmly pinned down.

The pixels narrow the source to the target or a faint star (Gaia G 17.3) only 8 arcseconds away, less than half a
TESS pixel. That star would need to dim by about 10%, which an eclipsing binary easily does. TRICERATOPS gives a
54-60% chance of a false positive. A ground-based telescope can separate stars 8 arcseconds apart, so one
transit observed from the ground would settle most of this.

![summary figure](figures/TIC237926599_summary.png)

*The dip, the place half an orbit later, and which star dims.*

## Key numbers

| | Value | From |
|---|---|---|
| Period | 11.1827 days | [data/target.json](data/target.json) |
| Dip depth | 1,546 ± 113 ppm (0.15%, TESS-SPOC) | [data/basic.json](data/basic.json) |
| Star | F/G-type, 1.18 solar radii, 1.09 solar masses, 515 parsecs, Gaia G 12.8 | [data/star.json](data/star.json) |
| Size if on the target | 4.6 Earth radii (4.3-5.2), TESS-SPOC | [data/fit_tess-spoc.json](data/fit_tess-spoc.json) |
| Possible culprit | Gaia G 17.3 star 8.0" away; would need a 9.8% eclipse | [data/nbr_feasibility.json](data/nbr_feasibility.json) |
| TRICERATOPS FPP | 0.54-0.60 over three runs | [data/fpp_adjusted.json](data/fpp_adjusted.json) |

## The tests

The last column asks: would an eclipsing pair of stars (blended in, or bound to the target) also pass this test? Where the answer is yes, passing is no evidence against it.

| Test | Result | What we found | Would a false positive also pass? |
|---|---|---|---|
| known | info | TOI-7879.01 from MIT's faint-star search; no other TOI, NASA detection or variable star at a related period within 10 arcminutes; no papers. | n/a |
| second_pipeline | pass | TESS-SPOC (19 sectors) and QLP (30 sectors) both show it: 1,546 ± 113 and 1,735 ± 115 ppm. | yes: a binary's eclipse shows in every pipeline |
| odd_even | pass | Odd and even dips match within 1.1σ. | yes, if the two stars are alike or it is diluted |
| secondary | pass | No second eclipse: 85 ± 121 ppm at phase 0.5 (TESS-SPOC). | yes, if diluted or the companion is dark |
| density | caveat | TESS-SPOC: star density 2.9 g/cc (0.4-7.7), consistent with our 0.93, path b 0.73. QLP prefers a grazing path (b 1.06), which would allow a much larger body. The two disagree. | often: a diluted eclipse on a similar star fits too |
| pixels | caveat | The target fits best over 11 sectors, but a G 17.3 star 8" away is only slightly worse (Δχ² 8.2, under the cutoff of 9 needed to exclude it; two G 21 stars are also not excluded, but they are far too faint). Fake dips on the target and on a neighbour 47" away come back where they were put. | no for a neighbour more than ~10" away; yes for one closer than the test can resolve |
| faint_neighbour | fail | The G 17.3 star 8" away is bright enough: a 9.8% eclipse would do it, and neither the pixels nor its own light curve can rule that out. | no for the stars it covers; unresolved stars are not covered |
| companion | info | RUWE 1.31 (79th percentile of similar stars). A companion star of 0.4-1.0 solar masses hosting the dip fits as well as the target, with a body of 7-13 Earth radii; 0.3 or less is disfavoured. | no for the host masses tested; an unseen star outside that range would |
| second_vetter | pass | LEO-Vetter raises no flag on either pipeline. | yes: most blends pass light-curve vetters |
| fpp | fail | TRICERATOPS FPP 0.54-0.60 over three runs, mostly an eclipsing or transited companion star; nearby-star part 0.12-0.14. Validation needs under 0.015. | n/a: it weighs every scenario |

## Caveats

- No sectors newer than the discovery search yet, so no held-out test.
- Gaia did not measure this star's speed precisely enough for the speed tests, and 11 days is too long for the egg-shape test.

## What would settle it

- One seeing-limited ground-based light curve during a transit: it separates the target from the star 8 arcseconds away.
- Then high-resolution imaging and spectra if it stays on the target.
- Nothing is submitted to ExoFOP without Derek's go-ahead.

## Files

- `numbers.md`: every number above, recomputed from the raw output named next to it.
- `data/`: the raw outputs (JSON/CSV) of each test. Scripts: `searches/toi-revet-batch-2026-11-26/scripts/`.

## Update, 27 Nov 2026
Still not settled. With 24 sectors and a calibrated test, the real dip (+6.0) matches fake dips on the target (+6.3 ± 8.0) and sits 2.8 scatters from fake dips on the 8" star (−15.0 ± 7.6): leaning to the target, short of the 3 needed. DECam has 27 images of the 8" star, none during a dip. One ground-based transit light curve still settles the neighbour; the larger remaining risk is a companion bound to the target, which needs spectra or imaging. Details: [27 Nov report](../../searches/settle-leads-2026-11-27/REPORT.md).
