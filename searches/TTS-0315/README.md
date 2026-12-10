# TTS-0315: Q-0032, pixel re-check of three giant-sized dips (Oasis and two more)

**Result:** DIPLO's pixel test now puts the dip on the target star for the two giant-sized leads (TIC 431909928 and
125604205), but still cannot be measured for Oasis (TIC 331695337, a Gaia DR4 candidate: this is a check of a Gaia
candidate, not a new find). Nothing is promoted: all three stay as they were.

**Idea and prediction (written before the run):** the newest DIPLO's pixel test should line up the images, and at least
Oasis should again point at its own star. Image alignment failing again stays "unmeasured", never a pass.
**Prediction half met:** the test ran for 2 of 3 stars; Oasis again failed to line up.

**Tools:** DIPLO 0.20.1 (PyPI latest; no release commit recorded by `hunt_diplo.py show`, `source: pypi-latest`),
`deep_tests_v17`, TESScut sectors passed in explicitly (script `scripts/s01_pixels.py`, from TTS-0207's s10b). One
signal per star, the strongest coherent peak from `searches/TTS-0207/data/gates_v10.json`. Source: TESScut via MAST.

| Star | Signal | Pixel host test | Detail (file) |
|---|---|---|---|
| Oasis, TIC 331695337 (TTC-0044) | 1.7864 d, ~0.14% in the diluted box | **unmeasured**: "no sector with in-transit cutout data" | data/pix_331695337.json |
| TIC 431909928 | 3.9576 d, ~1.2% | pass: target is the best host in 4 of 4 sectors, next best star worse by chi-squared 73 | data/pix_431909928.json |
| TIC 125604205 | 2.4158 d, ~1.0% | pass, weak margin: target best host, next best star (G 20.3, 8.5 arcsec away, too faint to make a 1% dip) worse by only 9.5; 3 of 4 sectors used (1 bad alignment) | data/pix_125604205.json |

Oasis already has its own difference-image result (TTS-0210: dip on Oasis in 5 of 5 sectors); that stays the answer.
The pixel test passing says "the dip is on the target", not "it is a planet": both giants are still 12 and 18 Earth
radii, so a small star or an inflated giant fits, and **TRICERATOPS was not run** (hourly runs cannot; unmeasured, queued
in Q-0107). Tiers unchanged: Oasis Unconfirmed signal; the other two stay unlisted giant-sized leads, not vetted.

**Not done (unmeasured):** the pixel test on upside-down and planted-fake dips (too slow for this slice), TRICERATOPS.
So the 125604205 pass with a 9.5 margin is weak evidence.

## Hunch
Hunch, not a finding: for crowded TESScut stars DIPLO's pixel alignment still fails on Oasis (now seen on 0.20.1), but
works on the two uncrowded giants (shifts 0.04-0.13 pixel, `data/pix_*.json`), so crowding near bright neighbours is
the likely cause.

## Suggested test improvements
- Oasis: `pixels.run` still says "no sector with in-transit cutout data" on DIPLO 0.20.1 with `deep_tests_v17`,
  although cutouts exist for all 4 sectors (1 star, hunch). Added to finding F-0013 (seen count rises). Cost: a
  measurement lost, no verdict changed.
