# TTS-0306: How small a moon could the Kepler data show? (exomoon sensitivity on real light curves)

**Result (prediction partly held up, so inconclusive): on real Kepler stars the cheap screens catch about 1 in 15 one-Earth-radius moons, about 1 in 3 at 1.5 Earth radii and about 7 in 10 at 2 Earth radii (at 0.25 of the Hill radius, 31 clean stars). A 90% catch is not reached by any moon a planet this size can physically hold, and 16 of the 47 stars cannot be tested at all.** Run 10 Dec 2026 on this machine (about 2 minutes per pass; no Actions run needed), plan committed at `4f778b4e` before the run. Written by Claude (`claude-sonnet-5-5`).

## Results (`data/`; tables `recovery_V1.csv`, `thresholds_V1.csv`, `per_star_V1.csv`; summaries `SUMMARY_V1.txt`, `SUMMARY_V2.txt`)
**Stars.** 47 read, 0 failed. **11 not measured** (fewer than 4 usable transits: gaps and a short list of transits), **5 confounded** (a screen fires on the real planet with nothing planted: K00139.01 timing, K01271.01 all four, K01375.01 extra dip, K01439.01 extra dip, K03791.02 timing and extra dip), **31 clean** and used for the main numbers. 5 of 36 measured stars (14%, 95% range 6-29%) fire with no moon: neighbouring planets, spots or an odd planet shape.

**How often a planted moon is caught (arm B, real stars, 31 clean, distance 0.25 Hill radius, V1 cutoffs):**

| Moon radius (Earth) | 0.5 | 0.75 | 1.0 | 1.25 | 1.5 | 1.75 | 2.0 | 2.5 |
|---|---|---|---|---|---|---|---|---|
| Caught | 4.4% | 4.2% | 6.6% | 17% | 32% | 50% | 72% | 0 of 20 |
| 95% range | 3-6% | 3-6% | 5-9% | 14-21% | 28-37% | 43-56% | 63-80% | 0-16% |
| Stars that can hold such a moon | 31 | 31 | 31 | 26 | 19 | 12 | 5 | 1 |

Only planets heavy enough (a moon above a tenth of its planet's mass is not a moon) can carry the bigger moons, so the right-hand columns rest on few stars. 50% is reached at **1.7 Earth radii** (all 31 clean stars; quiet stars 1.7, typical 1.9). The 90% line is never reached by any moon that can exist here (>2.0 on quiet stars). Closer-in moons are harder (0.10 Hill radius: 50% at 1.9) and farther ones easier (0.40: 1.6). By mass instead of size, the more honest scale across planets: moons with under 1% of their planet's mass are caught 4-6% of the time (V1) or 0-2% (V2), 1-3% of the mass 7-10%, 3-10% of the mass 26-27% (ranges in `SUMMARY_V*.txt`).

**Controls.**
- Upside-down null (fake planet, no moon, 6,669 check draws on data the cutoffs never saw): false alarms **3.82%** (3.4-4.3%) with the plan's cutoffs (V1), against the 1% aimed for. Right-side-up null (real dips in the noise): **5.88%** (4.9-7.0%).
- Because V1 missed its aim, **V2** (deviation, decided after seeing V1's check numbers *and* its moon numbers) sets each star's cutoffs from both null halves: false alarms 1.32% (1.1-1.6%), right-side-up 4.38%. Moon catch rates fall a little (1.0 Earth radius 6.6% either way, 0.5 Earth radii 0.2% instead of 4.4%, 1.5 Earth radii 33%, 2.0 Earth radii 69%); the 50% line is 1.6-1.9. V1 is the plan's headline; V2 is the safer reading for small moons, where V1's catches are mostly false alarms (V1's 0.5 Earth-radius catch of 4.4% sits at its false-alarm rate).
- Arm D (fake planet in upside-down real noise, 47 stars): 50% at 1.8-1.9 for all stars, the same as B within the ranges, so the real planet's imperfect shape costs little; noise dominates.

**Prediction check.** (1) Real worse than simulated: yes, by a lot. Quiet-star 50% at 1.6-1.7 (predicted 1.2-2.2, held); 90% beyond 2.0 (predicted 2.0-4.0, consistent but unmeasurable, because no heavier moon is physical for most of these planets). (2) D between simulation and B: no, D matched B. (3) A fires on 15-35%: 14% of measured stars, just under. (4) Check-half false alarm 0.5-3%: V1 3.8%, **missed**; V2 1.3%. (5) Small moons under 10%: held. (6) 10-20 stars unmeasured or confounded: 16, held. Under the rule written before the run this is *inconclusive*, not "held up". At the same moon-to-planet mass ratio the real stars are far worse than the 5 Dec simulation (simulated 50% at 0.16% of the planet's mass; real stars: under 2% caught up to 1% of the planet's mass), though the simulated hosts were Jupiter-like and these are lighter (about 15-180 Earth masses), so the two are not the same experiment.

## What this changes
- A Kepler moon search with these screens can only see moons of about 1.5 Earth radii and up around planets of 30+ Earth masses; most of the 47 planets could not show anything smaller even in principle, and 16 cannot be tested at all. This is a limit of the cheap screens and of these light curves, not a statement about moons.
- Anything the screens flag on a real star must pass the neighbour-planet and starspot gates first; 5 of 36 stars already fire without a moon.
- Next, if Derek wants: a fitted planet-plus-moon model for the screens' near misses, a second mass-radius rule (host mass is a guess here), and the held-out Kepler-1625b and 1708b checks. None was done.

## Deviations and caveats (all of them)
- Moon radii: the plan fixed PR 98's six sizes; after a first pass showed 0.5-4 Earth radii leaves most cells empty, the grid was made finer (0.5, 0.75, ..., 4) and the run repeated. The first pass's numbers (V1 50% at 1.7-1.9 Earth radii) were looked at before refining; the reported run is the second pass.
- V2 cutoffs, above. The plan's 200+200 null draws share data inside each half, so the quantile at 99.75% is rough; the 1% aim was not met by V1.
- Planet masses are a mass-radius guess; the Hill zone, moon-size limit and timing shift all scale with them.
- Light curves are Kepler long cadence PDCSAP through an unreleased reader; flares clipped upward only; no starspot model; one moon, circular orbits.
- The 47 are known planets and candidates (27 confirmed, 20 candidates), none from sealed set F, none of the held-out Kepler-1625b/1708b. No moon was claimed.
- Raw per-case screen numbers: `data/raw_per_star.tar.gz` (answer key and sha256 per star inside; `key_sha` in `per_star_V*.csv`). Scripts: `scripts/s01_star.py` (one star), `scripts/s02_grade.py`. Reader: derek/diplo `3429330`; generator `transit.moons` from DIPLO main `6087b13`.
- Source routes: Kepler files from archive.stsci.edu (the AWS copy was not needed), KOI numbers from the NASA Exoplanet Archive (answered; no mirror carries that table), TIC lookup from MAST.

## Hunch
none this run.

## Suggested test improvements
- The screens' cutoffs from 400 draws on one star's own data are noisy; a pooled, noise-scaled cutoff would hold the 1% aim.
- The moon generator should take a host mass from the catalogue where one exists, and be run with a second mass-radius rule.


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
