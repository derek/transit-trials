# TIC 55369219 (HD 34001): eclipsing pair with a third star on a 623-day orbit

**Status: survives (vetted). Not reported anywhere.**

## What it is
Two stars hotter than the Sun (about 6,700 K) eclipsing each other every **3.959 days**, about 940 light-years away (287 pc). Catalogues list half that period; Gaia's own orbit for the pair (3.95897 d) confirms the longer one. The eclipses run 5 minutes early and late in a clean cycle of **623 days** (1.7 years), with both kinds of eclipse moving together. That is what a third star in a 623-day orbit does.

## How we tried to kill it (26 Nov 2026)
| Test | Result |
|---|---|
| Re-timed from scratch (30 sectors, 348 eclipses) | 4.9 min, 623 d, e = 0.30: same as 24 Nov |
| Biggest wobble this star's own noise can fake (12 trials) | 0.36 min, vs 16 min real (47×) |
| Hidden fake wobbles at full, half, quarter size | All found, size within 2%, period within 0.5% |
| Pure noise | Flat |
| Primary vs secondary | Move together (differ by ≤0.4 min) |
| On the right star? Pixel test, 4 sectors | On target (0.8 ± 0.2"); no Gaia star within 100" is bright enough to cause the dip |
| Independent evidence | Gaia DR3 acceleration solution (significance 42), RUWE 4.3 |
| Already known? | 14 papers in SIMBAD (surveys and catalogues); no third-star claim |

## Caveats
- If the wobble were pure light travel, the third star would be at least ~1 solar mass. The direct gravity effect is about as big at this orbit size, so treat the mass as rough.
- Best next check: Gaia DR4 (2 Dec 2026). A 623-day orbit fits well inside DR4's span, so its data could show the third star's pull directly.

## Files
`figures/TIC55369219_etv_retest.png`, `figures/TIC55369219_timing_2026-11-24.png`. Data and code: [`searches/TTS-0002/stellar-retest-2026-11-26/`](../../searches/TTS-0002/stellar-retest-2026-11-26/).
