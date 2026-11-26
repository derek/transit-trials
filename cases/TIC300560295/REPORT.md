# TIC 300560295 (TYC 9179-1083-1): eclipsing pair with a hidden third star

**Status: survives, strong candidate. Not reported anywhere.**

## What it is
A pair of stars that eclipse each other every **20.588 days**, about 840 light-years away (256 pc, from a Gaia parallax that may be less reliable than usual because the star "wobbles" in Gaia's images). The eclipses arrive up to 18 minutes early and then 18 minutes late in a cycle of about **6 years** (2,217 days). The natural explanation is a third star: the eclipsing pair circles it, and both kinds of eclipse shift together, as they should. The eclipses have also doubled in depth since 2018 (about 2% to 4%), meaning the pair's orbit is slowly tilting, which a third star's pull can do.

## How it was found
Eclipse-timing search of 280 eclipsing binaries in TESS's southern continuous-viewing zone (24 Nov 2026): [`searches/third-body-search-2026-11-24/`](../../searches/third-body-search-2026-11-24/).

## How we tried to kill it (26 Nov 2026)
| Test | Result |
|---|---|
| Re-timed from scratch (42 TESS sectors, 86 eclipses) | 18.6 min, 2,217 d: same as 24 Nov |
| Biggest wobble this star's own noise and starspots can fake (12 trials) | 1.7 min peak to peak, vs 34.8 min real (20×) |
| Hidden fake wobbles at full, half and quarter size | All found, size within 2%, period within 5% |
| Pure noise (3 trials) | Flat |
| Primary vs secondary eclipses | Move together (differ by ≤1.2 min): third star, not a turning orbit |
| On the right star? Pixel test, 4 sectors | On target (0.9 ± 0.2"); the depth growth also shows up in our own pixel images |
| Independent evidence | Gaia DR3: RUWE 8.4 and an "acceleration" solution (its path across the sky curves) |
| Already known? | No third-star claim anywhere. It is on a 2024 planet-candidate list (DTARPS) and ExoFOP's community list, as a false alarm for a planet |

## Caveats
- If the wobble were only light travel time, the third star would weigh at least 1.6 Suns and would outshine the pair, which Gaia's brightness doesn't allow. So the third star's gravity must also be shifting the eclipses directly. The mass needs a full gravity ("photodynamical") model.
- Gaia DR4 (2 Dec 2026) should show the curved path more fully.

## Files
`figures/TIC300560295_etv_retest.png` (timing with the noise band), `figures/TIC300560295_timing_2026-11-24.png`. Data and code: [`searches/stellar-retest-2026-11-26/`](../../searches/stellar-retest-2026-11-26/).
