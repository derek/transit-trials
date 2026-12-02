# TTS-0157: looking for Stutter's hidden second planet (TOI-1434.01, 2 Dec 2026)

**Result: no second planet identified.** The six dip times of Stutter (TTC-0040, TOI-1434.01, TIC 138588540,
HD 102121) can be matched by an unseen second planet, but at many different orbits, so the timing alone cannot say
where it is. Most of the matches need a planet between about Neptune's and twice Jupiter's mass. If it orbited in
the same plane as Stutter, most of those matches would have shown their own dips in the TESS data, and nothing is
there; so the companion is probably tilted a little and never crosses the star as seen from Earth. The published
speed measurements rule out only the heaviest matches (above about 1.3 Jupiter masses), and Gaia DR4 only
companions of several Jupiter masses or more. No lone dip
in the TESS data passes the single-dip tests. The case stays an **Unconfirmed signal**.

## What, why, how

- **What:** Stutter's dips repeat every 29.87 days, but two of the six TESS dips arrive 3 to 4 hours late
  ([TTS-0138](../TTS-0138/README.md)). The usual cause of such timing shifts is a second planet whose gravity
  tugs on the first. We tried to find that second planet.
- **Why:** If the shifts come from a second planet, its period and mass are written into the pattern of the dip
  times. Finding it would turn an odd, stuck candidate into a two-planet system worth following up.
- **How:** (1) simulate the two planets' orbits in full (the TTVFast code) for second planets with periods from
  5 to 400 days, and keep those whose effect on Stutter matches the six measured dip times; (2) for each match,
  check whether the second planet would have crossed the star inside the TESS data, and whether a dip is there;
  (3) search the TESS light curve (SPOC) for any lone dip, with Stutter's own dips blanked out, real and upside
  down; (4) compare the matches with Gaia DR4 and the published speed measurements of the star; (5) predict
  when Stutter's next dips should come, which is what would tell the matches apart.

All scripts are in `scripts/`, run from the repository root in this order with the pinned DIPLO (0.4.0) and
`ttvfast` installed; inputs are the dip times in `searches/TTS-0138/timing/data/times.json`
(`provenance.json`).

## Steps and results

1. **Orbit simulations** (`ttvgrid.py` -> `data/grid_all_six_0.94.json`, `data/grid_without_s75_0.94.json`;
   `analyze.py` -> `data/summary_*.json`). Star 0.94 solar masses, Stutter 6 Earth masses (its mass barely matters
   for its own timing). The second planet's period range, 5-400 days, is cut into 120 slices; in each a
   global optimiser (differential evolution, 100 generations) tries masses up to 10 Jupiter masses, eccentricities
   up to 0.5 (Stutter's up to 0.3) and every starting position, both orbits in one plane, pairs that would
   get too close (within 3.5 shared Hill radii) refused. A match is a χ² under 9.49 against the six times (95% for
   4 degrees of freedom; the two straight-line numbers are fitted for every model). 918,288 simulations per run,
   about 6 minutes on 4 cores.
   - **All six dips:** matches found in 41 of 120 slices (1,287 matching models). Masses run from 2.4 to about
     3,000 Earth masses; 84% need 20 to 600 (Neptune to about two Jupiters). Two small-planet groups also fit:
     2.4-4.1 Earth masses just outside a 4:3 rhythm with Stutter (39.6-39.9 days) and 4.1 Earth masses at
     17.8 days.
   - **Without the shaky Sector 75 dip** (five times, seven unknowns): matches in 108 of 120 slices, 1.0 to
     3,200 Earth masses. Five times cannot pin anything down. Many of these fits fall apart when simulated on to
     2028 (1,750 of 2,289 tested stopped behaving like steady orbits), which is a sign they are unstable.
   - **The optimiser is not complete.** Re-running six slices with a different random start
     (`reseed.py` -> `data/reseed_check.json`) changed whether a match was found in 4 of 6 (95% range 30-90%):
     slices near 20.4 and 101.7 days gained matches, those near 56.7 and 196 days lost them. So "no match found"
     in a slice does **not** rule that period out, and the list of slices is an example of what fits, not a map.
2. **Would the second planet show its own dips?** (`predict.py`, `cdips.py` -> `data/cdips_*.json`). For up to 40
   matches per slice that also pass the speed limit in step 4, we took the second planet's own crossing times
   from the same simulation and stacked the TESS light at those times, comparing with the dip its mass implies
   (Chen & Kipping 2017 mass-size relation, star 0.74 solar radii; error = scatter outside the dip, doubled for
   red noise). A bookkeeping check that plants the expected dip and measures it again gives it back in full.
   - **All six dips:** in 201 of 231 matches (87%) the second planet would have crossed the star inside the TESS
     data, with dips of 290 to 31,000 ppm, and the light shows no such dip (more than 3 error bars short).
     All 30 left have every crossing in a data gap: 21 Saturn-like ones near 55-58 days (118-230 Earth masses,
     just outside a 2:1 rhythm), and 9 heavier or longer ones (72-197 days).
   - The two small-planet groups (39.8 and 17.8 days) would have given 290-540 ppm dips; the stacked light reads
     between −400 and +100 ppm (errors 58-106 ppm), so in the same plane they are excluded too.
   - So, unless it is a Saturn-like planet near 55-58 days whose crossings all fell in gaps, the second planet
     must orbit at a slight tilt to Stutter's orbit (a degree or two is enough for outer orbits, a few for inner
     ones) and never cross the star from our view. That is common in systems with large timing shifts (Kepler-88,
     KOI-142).
3. **Lone dips in TESS (SPOC)** (`single_check.py` -> `data/single_dips.json`). DIPLO's single-dip search on the
   SPOC light curve (Sectors 14, 15, 21, 41, 48, 75) with Stutter's six dips blanked (±0.4 day), real and upside
   down, each event measured with the frozen single-dip gates (`single_transit_gates_v4`). The SES gate is
   unmeasured for a one-star search, and the catalogue and asteroid gates were not run. **No event passes the
   measured gates in either direction.** The strongest real one (BTJD 2635.74, Sector 48, 6 hours, 672 ppm,
   SES 10.6) sits at a data gap's edge with a bump next to it (fails coverage, edge and bump gates); the strongest
   upside-down one (SES 21.1) sits in Sector 75's scattered light. The earlier repeating search with the same
   blanking found nothing above this star's cutoff either ([TTS-0138](../TTS-0138/README.md) step 5).
4. **Gaia DR4 and speed measurements** (numbers from `cases/TTC-0040/gaia_dr4/` and the case's literature).
   - Ground-based speeds (Soubiran et al. 2018: 7 speeds over 1,420 days, scatter 26 m/s): a wobble of the star
     above about 78 m/s (three times the scatter, rough) is ruled out. That removes 191 of the 1,287 six-dip
     matches, all of them heavier than about 1.3 Jupiter masses.
   - Gaia DR4 speeds (37, scatter 0.25 km/s against 0.29 km/s errors) rule out a wobble above about 0.2-0.45 km/s:
     a brown dwarf or star, not a planet.
   - Gaia DR4 positions: no orbit or acceleration solution and RUWE 0.98. Its 105 dated passes (895 CCD
     measurements, median error 0.107 mas each) are downloaded but **not fitted here**. As a rough guide, a
     wobble of 0.05 mas would probably have been noticed; that is about 2 Jupiter masses at 400 days and 6 at
     60 days. The second planets that match the timing are lighter, so Gaia cannot see them: no help either way.
5. **When the next dips come** (`pred_summary.py`, `fam.py` -> `data/families_*.json`, figure
   `figures/companions_fit.png`). TESS has not looked at the star since Sector 75 (Feb 2024; MAST lists no later
   SPOC light curve). The tess-point planning tables put it in Sectors 120, 126 and 127, about June 2027 and
   December 2027 to January 2028 (dates approximate). For the dip due around 14 June 2027, the six-dip matches
   predict anything from 6 hours early to 3.5 days late compared with a steady schedule: the Saturn-like group
   near 55-58 days says 2 to 4 hours late, the small planet near 39.8 days says 3 to 3.5 days late. One timed
   dip in 2027 would separate the groups; two or three would start to pin the period.

## Summary

The timing shifts are what a second planet would cause, and we show that a planet can cause them, but six dip times
leave its period open: matches exist from about 10 to 400 days, mostly Neptune- to Jupiter-mass. It most likely
orbits at a slight tilt (it doesn't show its own dips), and it is too light for Gaia to see. The decisive data are
more dip times (TESS in 2027, or ground-based timing) and precise speed measurements: the Saturn-like matches near
55-58 days would swing the star by 20-40 m/s, easy for a modern planet-hunting spectrograph.

## Caveats

- Both planets were simulated in one plane, which is how the matches were found; a tilt changes the timing a little.
- The optimiser is not complete (step 1): the slices with and without matches are examples, not a map.
- The Sector 75 time is shaky (its red-noise factor is 5.1). Without it, almost any period fits.
- The mass-size relation used for the second planet's dip is an average; a denser planet would give a smaller dip.
- The single-dip check covers SPOC data only; Sector 74 is unmeasured (the star sat on the detector's edge).

## Suggested test improvements

- **A timing-aware toolkit fit** (already suggested in TTS-0138, now a second time on this case): DIPLO's fold
  assumes a steady beat, so a planet with timing shifts can fail the fold-based tests. A "fit each dip at its own
  time" option would let the vetting tests run properly on such signals. Worth doing only if it recurs on another
  star (on watch).
- **Report unstable fits.** When the toolkit or a case fits timing shifts with simulated orbits, run each match
  forward a few years and drop those that fall apart; here 1,750 of 2,289 five-dip fits did.

## Note on the number

This search was first numbered TTS-0155 and renumbered TTS-0157 before merging (another search took 0155). Its two
verdicts-table rows (run `stutter-companion-tts0155`) keep the old path in `code_version`, as rows are never edited.

## Regenerating the data

Install the pinned DIPLO (`pip install --require-hashes -r requirements.lock && diplo-setup`) and `pip install ttvfast`.
Then, from the repository root: `python searches/TTS-0157/scripts/ttvgrid.py searches/TTS-0138/timing/data/times.json all_six 0.94`
(and `without_s75`), then `analyze.py`, `predict.py`, `cdips.py` and `fam.py` with `<which> 0.94`
(`fam.py` takes the `pred_` file path), `single_check.py`, `reseed.py`, and `fig.py all_six 0.94 searches/TTS-0157/figures/companions_fit.png`.
The light curve comes through `lccache`. `data/pred_without_s75_0.94.json` is 6.8 MB, so it is not stored;
`predict.py without_s75 0.94` writes it again. Differential evolution is seeded, so a re-run gives the same fits.
