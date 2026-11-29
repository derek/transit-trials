# TTC-0035 Quartet: TYC 74-1254-1 (TIC 454140642)

**Result (Known system, not a candidate and not our find): four stars in two eclipsing pairs, reported and measured by Kostov et al. (2021). The
published orbits, run forward with gravity, predict the eclipses TESS recorded in late 2025, almost five years after the
paper's data, to about 4 minutes.**

TYC 74-1254-1 looks like one ordinary star about 1,170 light-years away. It is really four stars, each a little heavier
than the Sun, in two pairs. In each pair the two stars pass in front of each other, so TESS sees two sets of eclipses:
pair A every 13.6 days and pair B every 10.4 days. The two pairs circle each other every 432 days on an oval orbit,
coming within 1.26 times the Earth-Sun distance. All three orbits lie within half a degree of one plane. Kostov and
colleagues worked this out in 2021 from TESS, older sky surveys (WASP, ASAS-SN), eclipse timing from the ground and
spectra that show all four stars' lines. This is their find, not ours.

## What we checked (29 Nov 2026, [TTS-0080](../../searches/TTS-0080/README.md))

1. **The eclipses, timed again.** We timed all 28 dips in TESS sectors 5 (2018), 32 (2020) and 98 (Nov 2025 - Jan 2026).
   Of the 15 clean 2018-2020 eclipses that the paper also timed, 12 agree to within a minute; three of pair B's
   shallower eclipses in December 2020 come 4-6 minutes later in our timing.
2. **Does the published model still keep time?** We started the four stars on the paper's orbits and let gravity move
   them. Put in exactly as printed, the paper's starting periods drift away from its own eclipse times by hours (the
   paper warns these instantaneous values are not for timing), so we first nudged the two starting periods by 0.0029
   and 0.0013 days to match the paper's 47 eclipse times. Then, with nothing fitted to 2025, the model predicted the 9
   clean eclipses of sector 98 to 4.3 minutes (rms), against 2.2 minutes for 2018-2020. A fixed schedule misses them by
   129 minutes; pair A's eclipses now come about three hours early. Rule set before the comparison: under 3 times the
   2018-2020 error and under half the fixed schedule's. **Passed.**
3. **Are all the eclipses on this star?** The centre of the light in TESS's 2-minute images does not move during either
   pair's eclipses (0.002 ± 0.008 and 0.014 ± 0.021 arcseconds), so any other source would have to sit within about an
   arcsecond. Kostov et al.'s spectra, which show all four stars, settle this anyway.

Something we noticed: in 2018 pair A's second eclipse was the deeper one (9.0% against 8.7%); in 2025 it is the
shallower (8.2% against 9.5%). Pair A's orbit is slightly oval and slowly turns (one full turn in about 70 years, by the
paper's numbers), so the two stars now pass a little closer in front of each other at one eclipse than at the other.

## Numbers (all from Kostov et al. 2021, Table 6, unless marked)

| | |
|---|---|
| Pair A | 13.62 days; stars of 1.195 and 1.146 Suns, 1.26 and 1.16 times the Sun's width, 6,434 and 6,303 K |
| Pair B | 10.39 days; stars of 1.146 and 1.105 Suns, 1.16 and 1.09 times the Sun's width, 6,303 and 6,188 K |
| Outer orbit | 432.1 days, eccentricity 0.32; 1.26 to 2.46 AU apart |
| Mutual tilts | 0.25° (A against B), 0.37° and 0.47° (each against the outer orbit) |
| Age | about 1.9 billion years |
| Distance | 359 parsecs (about 1,170 light-years; Gaia EDR3) |
| Eclipse depths in 2025 (ours) | 8.2% to 9.5% |
| Timing forecast (ours) | 4.3 minutes rms on 9 eclipses, Nov 2025 - Jan 2026 |

## Caveats

- The stars' masses, sizes and orbits are the published model, not our measurement.
- Our gravity model is Newtonian point masses only (no tides, no relativity); by the paper's numbers those add about a
  thousandth to how fast the orbits turn.
- The starting periods were nudged to fit the paper's own eclipse times (before 2021); see `data/compare.json`.

## Files

- `scripts/tess_eclipses.py`, `scripts/nbody.py`, `scripts/compare.py`, `scripts/centroid.py`, `scripts/figures.py`,
  `scripts/make_quad_sim.py` (in that order; method in [TTS-0080](../../searches/TTS-0080/README.md)).
- `data/kostov2021_table6.json` (published numbers, copied by hand), `data/kostov2021_eclipse_times.csv` (the paper's
  Tables 4-5), `data/tess_eclipses.csv`, `data/compare.json`, `data/model_eclipses.csv`, `data/centroid.json`.
- `quad-sim.json`: data for the orbit player on the case page (a picture of the published model).
