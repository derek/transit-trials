# TTS-0306: How small a moon could the Kepler data show? (exomoon sensitivity on real light curves)

**Status: plan and prediction written before any run (10 Dec 2026). Results are added below after the run.**

## In plain words
A moon around a distant giant planet would nudge the planet's dips: they would come a few minutes early or late,
change length a little, and the moon would add a tiny dip of its own. Before looking for real moons we measure how small a
moon we *could* see. We take real Kepler light curves of known long-period planets, secretly plant fake moons into them,
and count how often three cheap screens (timing, duration, extra dip; `transit.moon_screens` from DIPLO) notice. The earlier
number (DIPLO `docs/MOON_SENSITIVITY.md`, 5 Dec) used made-up light curves; this run uses the real noise, gaps, starspots and
neighbouring planets of real stars. **No real moon is searched for here, and no real star's own timing is judged.**

## IDEA
Plant moons of 0.5 to 4 Earth radii (three distances from the planet) into the real Kepler light curves of the 47 known
planets that DIPLO's 5 Dec count called worth screening (orbit 100 days or more, 3.5 Earth radii or bigger, at least 4 transits,
star noise 100 ppm or lower; `diplo/docs/moons/kepler_targets_p100_r3.5_n100.csv`). Measure the smallest moon each kind of star
gives away, with controls that have no moon.

## Method (fixed now)
1. **Data**: Kepler long-cadence PDCSAP light curves through DIPLO's Kepler reader (derek/diplo PR 237, branch
   `claude/project-thread-kq84mp`, commit `3429330`; unreleased). Quality-flag 0 points only; points more than 5 sigma
   brighter than the local level are dropped (flares, cosmic rays); nothing is removed on the dim side.
   Planet numbers (period, first transit, depth, impact parameter, a/R*, star radius) come from the NASA Exoplanet Archive
   `cumulative` table, fetched and saved in `data/koi_inputs.csv` (the exact fetch time and sha256 are in `data/koi_inputs.source.txt`).
   Planet mass (needed for the zone where a moon stays bound, the Hill radius) is not measured for most; it comes from the mass-radius
   rule M = (R/0.9)^(1/0.589) Earth masses, capped at one Jupiter mass. That rule is a guess and is stated as one.
2. **Generator**: DIPLO's `transit.moons` (PR 98). Same physics and same ideas as the earlier grid: moon radius 0.5, 1, 1.5, 2, 3, 4
   Earth radii; distance 0.10, 0.25, 0.40 of the Hill radius (jittered 25%); random phase, tilt 0-30 degrees; moon density 0.8 of
   Earth's. A moon heavier than a tenth of its planet is skipped (not a moon).
3. **Arms** (every one uses the same screens and the same per-star cutoffs):
   - **A, real star, no planting** (no-moon control): what the screens say about the real planet as it is. Anything that fires here
     (a neighbouring planet, starspots, a real moon) is a limit, not a find. A star that fires in A is *confounded* and is
     counted as **not measured** for recovery, listed separately, never as a pass.
   - **B, real star + moon**: the moon's three effects are added to the real planet's real dips (the flux is multiplied by the
     ratio: planet-with-moon over planet-alone, at the catalogue ephemeris). This is the answer the run exists to give.
   - **C, upside-down null**: the real flux is flipped (2 minus flux) and a fake planet of the same size is planted *alone* at
     a made-up epoch away from the real transits. Sets each star's cutoffs (200 draws, epoch offsets 0.15-0.50 of the period)
     and checks them on 200 more (offsets 0.50-0.85, so no data is shared with the setting half). Also run right-side-up
     (60 draws) to see if real dips (not just noise) fool the screens.
   - **D, fake planet + moon in upside-down real noise** (offsets 0.50-0.85): the real noise but a perfectly known planet, so the
     difference between D and B is the cost of a real, imperfect planet.
4. **Grading order**: the answer key (every planted case and its seed) is written and its sha256 recorded first; cutoffs come only
   from the first half of arm C; nothing in B or D is looked at to change them; then B, D and A are scored. Per-star cutoffs: each
   of the four screens at the level where "any screen fires" is wrong about 1% of the time on arm C's setting half (as in PR 98).
5. **Not measured** (never a pass, never zero): fewer than 4 usable transits (a transit needs 80% of its cadences), the light curve
   cannot be read, or the star fires in arm A. Counted and listed per star.
6. Every recovery fraction has a Wilson 95% range. Sizes are quoted as "smallest radius caught 50% and 90% of the time", by
   straight lines between grid points, at distance 0.25 of the Hill radius, pooled over stars of the same noise class
   (quiet: 6-hour noise <= 60 ppm; typical: 60-100 ppm), plus each star alone in `data/per_star.csv`.
7. Held-out answers Kepler-1625b and Kepler-1708b are not in the 47 and are not used. Sealed blind set F stars are not used (all 47
   are on set F's own excluded list). No setting is tuned to a star.

## PREDICTION (written before the run)
The earlier simulated numbers were best-case ("a ceiling"). On real stars I expect:
1. **Real is worse than simulated.** Pooled over quiet stars at 0.25 Hill radius, 50% caught at 1.2-2.2 Earth radii and 90% caught at
   2.0-4.0 Earth radii (the simulation said 0.8 and 1.0-1.8). Typical stars a further 0.5-1.0 worse.
2. Arm D (fake planet in real noise) lands **between** the old simulation and arm B.
3. Arm A fires on **15-35%** of stars with no planting (neighbouring planets, spots), so about that share of stars is confounded.
4. The upside-down check half's false-alarm rate is **0.5-3%** (set by design near 1%); the right-side-up null is higher than the
   upside-down null.
5. A 0.5 Earth-radius moon is caught **under 10%** of the time everywhere. Moons at 0.10 Hill are harder than 0.40.
6. 10-20 of the 47 stars end up not measured or confounded.
**Held up if** the quiet-star 90% size is within 2.0-4.0 Earth radii **and** arm A fires on 15-35% of stars. **Did not hold up if**
the real-star numbers match the simulation's (90% under 1.8). Anything between is *inconclusive*.

## What a result here cannot say
It says nothing about whether any real star has a moon. A Kepler-only moon signal stays capped at Weak candidate. Timing alone
cannot tell a moon from a neighbour planet; spots can fake both (PR 98 controls). The screens are not the final fit.
