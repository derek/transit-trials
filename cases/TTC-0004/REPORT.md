# TIC 167208380 (EBLM J0629-67): a tight triple star?

**Status: survives. The most unusual of the six. Not reported anywhere.**

## What it is
A Sun-like but hotter star (about 6,800 K) with a small red-dwarf companion that passes in front of it every **18.32 days**, about 2,400 light-years away. It was found in 2017 by the EBLM project, which measured the orbit from the star's velocity and noted an unexplained slow drift.

Our TESS timing shows the eclipses shifting by **up to two hours** (127 minutes peak to peak) over months. You can see it by eye in the raw data (`figures/raw_eclipses.png`). The eclipses also got 30-50% deeper between 2020 and 2026.

## Why that points to a close third star
- Light travel time alone can't do it: it would need a third star of over 70 Suns. So a nearby third star must be tugging the pair's orbit directly. That happens when the third star is fairly close (outer orbit likely months to a few years).
- The deepening eclipses mean the pair's orbit is tilting, the classic sign of a tight triple.
- Gaia DR3 independently sees the star's path curving (acceleration solution, RUWE 3.2), and its own orbit for the pair (18.33 d) matches the eclipses.

## How we tried to kill it (26 Nov 2026)
| Test | Result |
|---|---|
| Re-timed from scratch (24 sectors, 30 eclipses) | Same pattern as 24 Nov |
| Biggest wobble this star's own noise can fake (12 trials) | 5.9 min, vs 127 min real (21×) |
| Hidden fake wobbles at full, half, quarter size | All found, size within 6%, period within 1% |
| Pure noise | Flat |
| On the right star? Pixel test, 4 sectors | On target (0.4 ± 0.2"); the EBLM velocity orbit also ties the eclipses to this star |
| Already known? | Only the 2017 discovery paper, plus catalogue listings; no third-star claim |

## A problem we found and fixed
The original timing method used fixed time windows, which clipped eclipses that had moved this far. The method now follows each eclipse. The numbers barely changed.

## Caveats
- The outer orbit's period isn't pinned down: TESS only watches this star part of each year.
- Next step: a full gravity model, and Gaia DR4 (2 Dec 2026).

## Files
`figures/TIC167208380_etv_retest.png`, `figures/raw_eclipses.png`, `figures/TIC167208380_timing_2026-11-24.png`. Data and code: [`searches/TTS-0002/stellar-retest-2026-11-26/`](../../searches/TTS-0002/stellar-retest-2026-11-26/).
