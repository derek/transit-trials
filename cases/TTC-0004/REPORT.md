# EBLM J0629-67, TIC 167208380 (EBLM J0629-67): a tight triple star

**Status: survives. On 28 Nov 2026 we measured the third star's orbit: 907 days, about 0.83 Suns.** The 2017 velocity paper hinted at a third body; this is the first measurement of it.

## The third star's orbit (28 Nov 2026)
The third star circles the eclipsing pair every **907 days** (about 2.5 years) on an oval path (eccentricity 0.52), coming within about 1.2 times the Earth-Sun distance of the pair at its closest and going out to about 3.9. It weighs about **0.83 Suns** (0.76 to 0.88), likely an orange (K-type) dwarf too faint to see next to the bright star. Each time it swings close, it kicks the pair's orbit: the eclipses then jump by more than an hour within a few months, which is the "jitter" we saw. Its pull is also slowly tilting the pair's orbit, which is why the eclipses are getting deeper.

How we know, in short (details and every number: [`orbit-model/README.md`](orbit-model/README.md)):
- **Every eclipse timed** in three NASA/MIT pipelines, 2018 to 2026: 44 main eclipses (adding a year, 2018-19, that the first look did not use) and 19 shallow second eclipses we found while checking the period. The odd/even check confirms the 18.32-day period.
- **One gravity model** of three stars fits all of them, the main eclipses to about a minute.
- **Predict the future:** fitted from scratch without the 2025 data, it forecast the nine 2025 eclipses to within 12 minutes, while they moved by about 100 minutes against a fixed schedule.
- **No other orbit fits:** random starts from 70 to 3,000 days all end at 906 to 909 days or fit at least 30 times worse.
- **Robust:** changing the stars' masses, dropping parts of the data or re-timing the eclipses keeps the orbit at 907.0 to 907.2 days. Planted fake orbits come back (a 700-day one exactly; a 1,300-day one only roughly).
- **Matches the 2017 velocity orbit** it never saw (shape of the inner orbit). Three numbers agree less well: the 2017 period, Gaia DR3's eccentricity, and Gaia DR3's curved sky path (right direction and rough size, not within Gaia's errors).

What it does not tell us yet: the tilt between the two orbits and when the eclipses will stop (the depth data and the stars' sizes disagree a little; a full light-curve model is the fix). Nobody has seen the third star.

**Gaia DR4 (2 December 2026)** should show the bright star's light centre looping every 907 days, about 1 milliarcsecond across (half the long axis), with its closest pass between 31 January and 5 February 2018, and its speed swinging by about 10 km/s on top of the 18-day orbit (case predictions P2 and P3). Gaia's snapshots cannot test the eclipses themselves: none of them fell inside an eclipse.

## What it is
A Sun-like but hotter star (about 6,800 K) with a small red-dwarf companion that passes in front of it every **18.32 days**, about 2,400 light-years away. Its orbit was measured in 2017 by the EBLM project from the star's velocity (Triaud et al. 2017), which also found a slow drift that the paper says is "indicative of an outer third body", without measuring that body.

Our TESS timing shows the eclipses shifting by **up to two hours** (127 minutes peak to peak) over months. You can see it by eye in the raw data (`figures/raw_eclipses.png`). The eclipses also got 30-50% deeper between 2020 and 2026.

## Why that points to a close third star
- Light travel time alone can't do it: it would need a third star of over 70 Suns. So a nearby third star must be tugging the pair's orbit directly. That happens when the third star is fairly close (outer orbit likely months to a few years).
- The deepening eclipses mean the pair's orbit is tilting, the classic sign of a tight triple.
- Gaia DR3 independently sees the star's path curving (acceleration solution, RUWE 3.2), and its own orbit for the pair (18.33 d) matches the eclipses.

## How we tested it (26 Nov 2026)
| Test | Result |
|---|---|
| Re-timed from scratch (24 sectors, 30 eclipses) | Same pattern as 24 Nov |
| Biggest wobble this star's own noise can fake (12 trials) | 5.9 min, vs 127 min real (21×) |
| Hidden fake wobbles at full, half, quarter size | All found, size within 6%, period within 1% |
| Pure noise | Flat |
| On the right star? Pixel test, 4 sectors | On target (0.4 ± 0.2"); the EBLM velocity orbit also ties the eclipses to this star |
| Already known? | The 2017 orbit paper (Triaud et al. 2017, 2017A&A...608A.129T) saw a velocity drift it calls "indicative of an outer third body", with no orbit or mass; plus catalogue listings. Corrected 28 Nov 2026 (it used to say "no third-star claim") |

## A problem we found and fixed
The original timing method used fixed time windows, which clipped eclipses that had moved this far. The method now follows each eclipse. The numbers barely changed.

## Caveats
- ~~The outer orbit's period isn't pinned down: TESS only watches this star part of each year.~~ Measured 28 Nov 2026: 907 days (above).
- Next steps: Gaia DR4 (2 Dec 2026), and a full light-curve model of all three stars.

## Files
`figures/TIC167208380_etv_retest.png`, `figures/raw_eclipses.png`, `figures/TIC167208380_timing_2026-11-24.png`. Data and code: [`searches/TTS-0002/stellar-retest-2026-11-26/`](../../searches/TTS-0002/stellar-retest-2026-11-26/).
