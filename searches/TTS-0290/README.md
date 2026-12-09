# TTS-0290: Vetting the 5 neighbour leads of TTS-0287

**Result: none of the 5 leads is shown to be bound to its orbit star, and one (Gaia 571729798584813312) is shown not bound. One lead, Gaia 1937497512876953472, stays alive: its speed test is unsettled (not failed) and our astrometry refit finds a 2,800-day orbit on top of the 4.09-day velocity signal. The other 3 could not be speed-tested. All stay Unconfirmed signals.**

The 5 neighbours come from TTS-0287 (velocity period signal, not in Gaia's orbit tables). Each was paired with its orbit star (`data/pairs.json`) and put through the tests used for the Swarm groups, unchanged: the all-visits and clean-visit speed tests of TTS-0259 and TTS-0283 (scripts copied from TTS-0284 into `scripts/`, with the neighbour's own velocity period removed from its systemic-speed fit) and our own orbit refit from Gaia's per-visit positions with 60 shuffled copies (TTS-0254 script, run locally; no Actions run).

| Neighbour (Gaia DR4) | Velocity period (TTS-0287) | Separation | Speed tests (3D gap range against escape speed) | Own astrometry refit |
|---|---|---|---|---|
| 1937497512876953472 | 4.09 d | 57.4 arcsec | unsettled in both: 1.28-1.65 km/s against 1.33 | orbit of 2,799 d, beats all shuffles (not the 4.09 d) |
| 571729798584813312 | 1,854 d | 45.7 arcsec | **not bound** in both: 2.39-2.53 against 1.40 | orbit of 2,321 d, beats all shuffles (velocities say 1,854 d) |
| 2055671545182327680 | 5.33 d (quiet astrometry, RUWE 1.0) | 17.3 arcsec | unmeasured: the orbit star has no parallax or motion in Gaia's main table (the pairing used its orbit-table values) | trend only; no orbit |
| 6093381604489726848 | 5.35 d | 5.6 arcsec | unmeasured: too few velocity visits on a star | trend only (fit unreliable: RUWE 15, bright neighbour 5.6 arcsec away) |
| 6536153970619060864 | 1.54 d | 11.0 arcsec | unmeasured: too few velocity visits | trend only (20,000 d, past the data span) |

## What this says
- **No lead is a vetted member of a bound system.** The speed test could not give "bound" for any; it gives "not bound" for one and "unsettled" for one.
- **Gaia 571729798584813312 is a real binary on its own** (velocity and astrometry both show a 1,850 to 2,320-day orbit; the two periods differ by 25%) that moves with its orbit star's sky position but is too fast relative to it to be bound at that separation. It is a lead for a binary, not for a multiple system with its orbit star.
- **Gaia 1937497512876953472 is the one to keep:** two independent signals on one star (a 4.09-day velocity signal and a 2,800-day astrometric orbit, RUWE 36.9), a pair whose speed test is a toss-up, and a 57 arcsec separation. The velocity period cannot be seen in position data (a 4-day orbit is too small), so the two signals do not contradict each other, but they are not confirmation of each other either.
- The 3 unmeasured leads are unmeasured, not failed.

## Limits
- Few velocity visits (43 to 54 on the two graded pairs; under 12 usable on two of the three ungraded) and the same blending caveats as TTS-0283.
- The astrometry refit on stars with large RUWE or a bright neighbour a few arcsec away is unreliable (two fits ran to periods past the data span); a long-period "trend only" there is not evidence against the velocity signal.
- 5 stars is too few to say how often this kind of lead survives.

## Suggested test improvements
- Fit the orbit star and neighbour astrometry together (a pair fit) so a close bright companion does not wreck the neighbour's refit.
- Use the neighbour's own parallax and motion from the orbit table when the main table has none (the second lead).
- Get more velocity visits for the three ungraded leads.

Hunch: none this run. Sources: ESA Gaia DR4 TAP and bulk files, 9 Dec 2026. Write-up by Claude (Sonnet 5.5). Earlier steps: [TTS-0287](../TTS-0287/README.md), [TTS-0284](../TTS-0284/README.md).
