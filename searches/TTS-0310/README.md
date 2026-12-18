# TTS-0310: Tilted orbits, second run: vetting the 20 strongest mismatch leads (queue file Q-0122)

**Result: only 8 of the 20 leads are explained by cheap checks (40%, 95% range 22-61%), so the prediction that most would be explained was missed. Six are already labelled false positives by NASA's follow-up group, one is a listed eclipsing binary, one has its dip well off the target in NASA's own difference image. The other 12 are not explained (5 plain candidates, 5 that NASA already calls ambiguous, 1 on a published list, 1 confirmed object); none is vetted beyond the cheap checks. No candidate.** A separate measured finding: a star pair seen away from edge-on goes with a false-positive label twice as often (36% against 18%, ranges 27-45% and 14-23%, which do not overlap).

## The idea in plain words
In [TTS-0269](../TTS-0269/README.md) we listed 107 stars where NASA has a planet candidate but Gaia says the star's companion orbit is seen far from edge-on. A transit needs an edge-on view, so each is either a planet tilted away from its stars (rare, interesting), a false alarm, a dip from another star, or a wrong Gaia orbit. This run takes the 20 strongest (tilt error up to 2 degrees, 45 or more degrees from edge-on; list rule written in the queue file before the run) and asks the cheap questions.

**Prediction (from the intro):** most of the 20 would turn out to be known false positives or neighbour-star dips; anything left would only be a lead. **Missed:** 8 of 20 explained (40%, 95% range 22-61%; the range includes half, so this is not a clear miss either way).

## Rule for what counts as explained (decided before the second-solution, crowding, listing and difference-image checks were read; the NASA label and Gaia solution list were read first)
Explained = any of: NASA's follow-up group (TFOPWG) says false positive; a listed eclipsing binary at the same period (1x, 2x, 1/2); NASA's difference-image offset 3 or more sigma from the target. A confirmed planet is a known answer, not a lead. Everything else stays a lead. When in doubt it stays a lead (not a pass). Nothing here changes a gate or cutoff.

## What we found (`data/vet20_step1.csv`, `data/tce_offsets.csv`, `data/prsa_check.csv`, `data/tic_info.csv`, `data/simbad_lit.json`)
| Group | TOIs | Count |
|---|---|---|
| NASA label "false positive" (TFOPWG, ExoFOP 8 Dec 2026) | 4143.01, 2042.01, 1368.01, 4130.01, 4300.01, 2675.01 | 6 |
| Listed eclipsing binary at the same period (Prsa+2022, 0.7651 d) | 445.01 | 1 |
| Dip 12 arcsec off the target, 3.8 sigma (SPOC difference image) | 1413.01 | 1 |
| Already on a published list (T16, Roth+2026) | 7733.01 | 1 (not counted as explained) |
| Confirmed planet or brown dwarf (BD-14 3065 b, [A&A 688, A120 (2024)](https://ui.adsabs.harvard.edu/abs/2024A%26A...688A.120S)) | 4987.01 | 1 (a known answer) |
| NASA's own label is "ambiguous planet candidate" | 7014.01, 2740.01, 3302.01, 1012.01, 2030.01 | 5 |
| Unexplained candidates (PC) | 6658.01, 3312.01, 991.01, 7923.01, 5458.01 | 5 |

- **Second Gaia solution:** 15 of the 20 stars have a second Gaia solution, and all 15 give the same tilt (within 5 degrees). Both come from one fit of the same orbit, so this is no independent check. The other 5 have only one solution: *unmeasured*, not agreement. The tilt mismatch itself is therefore not a fluke of one solution type.
- **Known answer:** the one confirmed object (TOI-4987, published as a confirmed object with a 4.29-day orbit) is also a tilt mismatch (62 degrees from edge-on, Gaia period 1,027 days). So a mismatch does not prove a false alarm; the planet's orbit need not match a wide pair, or the Gaia solution (an "OrbitalAlternative" one) is off. We cannot tell which.
- **Which star owns the dip (SPOC difference-image offset):** measured for 10 of 20 stars (those with a NASA TCE at the TOI period; 2-minute targets only). 8 of the 10 are within 3 sigma of the target (0.2-2.5 sigma), 1413.01 is 3.8 sigma, 4130.01 is 13.7 sigma (already a false positive). The other 10 stars have no TCE: *unmeasured*. Our own pixel test was not run in this slice.
- **Crowding (TIC contamination ratio):** high for 991.01 (0.55, an A star), 4300.01 (0.24), 7923.01 (0.21) and 7014.01 (0.28); low (under 0.06) for 445, 4987, 1012, 2030, 5458, 3302, 1413 and others. 3312.01 and 6658.01 have no TIC ratio (*unmeasured*).
- **Odd-even statistic (SPOC):** 3312.01 is 4.6 (high; its dip is 3.8% deep, so likely an eclipsing pair). All others measured are under 3.
- **Literature:** the ADS search that `tools/literature.py` uses was unreachable from this container (the connection was refused; the script hung over 100 seconds), and no other copy of ADS exists. As the nearest same-purpose source we read every paper SIMBAD links to each star (Harvard copy, `data/simbad_lit.json`). That is not a full-text search: "nothing found" is *unmeasured*, not proof a find is new. 5458.01 and 2030.01 have no SIMBAD papers at all. 1413.01 is a flagged spectroscopic binary (SIMBAD) with speckle-imaging surveys; 4987.01's papers describe it as a confirmed object.
- **Not measured:** our own pixel test, LEO-Vetter, TRICERATOPS (never in an hourly run; queued in Q-0107), light-curve odd/even for the 10 stars without a TCE, and the ADS full-text search.

## A side result: does the tilt mismatch predict a false alarm? (`scripts/fp_rate.py`, `data/fp_rate.json`)
Of the 107 mismatch stars from TTS-0269, 38 are labelled false positive by TFOPWG: 36% (95% range 27-45%). Of the 306 stars with an aligned or uncertain tilt, 55 are: 18% (14-23%). The ranges do not overlap, so the mismatch does go with false alarms. The 20 strongest give 6 of 20 (30%, 15-52%), consistent with both. Caveat: a "false positive" label often comes from the star being a close pair, which is also why Gaia lists an orbit, so the two measures are partly linked.

## Hunch
Hunch (not a finding): the star-pair tilt could help rank TOI candidates for follow-up, because mismatch stars are about twice as likely to be false positives (`data/fp_rate.json`). A test on independent data (Gaia DR3 two-body orbits) is the new hunch file.

## What a lead needs next
The five unexplained candidates (6658.01, 3312.01, 991.01, 7923.01, 5458.01) need our own pixel test, odd-even from the light curve, LEO-Vetter, TRICERATOPS and an ADS look-up; queued. 5458.01 looks cleanest (on target at 0.7 sigma, odd-even 0.1, crowding 0.02) and is only a lead.

Data sources: ExoFOP TOI list, 8 Dec 2026 (shared cache); Gaia DR4 orbit file from TTS-0269 (Heidelberg TAP); TIC through DIPLO's `lccache`; SPOC TCE list fetched 26 Nov 2026 (`known.lists()`); VizieR Harvard (Prsa+2022); SIMBAD Harvard TAP. ADS: no answer. DIPLO 0.20.1 (newest release, source pypi-latest, commit 6e5aa99e, `hunt_diplo.py show`); no DIPLO search code was run (catalogue checks).

## Suggested test improvements
none

## Follow-up on the five unexplained leads (Q-0143, 18 Dec 2026)
**Result: none of the five survives. Three are ruled out, two could not be measured (neither counts as a pass).** DIPLO 0.20.1, own search on each star's light curve, then the cheap gates and `deep_tests_v17` without TRICERATOPS (`scripts/q0143_deep.py`, `data/q0143_deep.json`). The ADS literature look-up and TRICERATOPS were not run: unmeasured.
| TOI | TIC | Result |
|---|---|---|
| 3312.01 | 332314607 | Ruled out: pixel test puts the dip on a faint neighbour (Gaia DR3 4037914126216469888, G=21.0, 4.9" away), not the target |
| 991.01 | 7561203 | Ruled out: star density test fails (b 0.92) and Gaia radial-velocity scatter 8.65 km/s is above the 8.42 cut |
| 5458.01 | 367434266 | Ruled out: V-shaped dip, pixel test puts it on a neighbour (G=16.7, 3.9" away), RV scatter 18.2 km/s |
| 7923.01 | 347030355 | Unmeasured: density fit missing, pixel control not recovered, Gaia RUWE and companion flags raised. Stays a lead only |
| 6658.01 | 292221593 | Unmeasured: our search finds no peak at 5.65 d (NASA's depth is only ~200 ppm, below what we detect here) |
Note that 5458.01, called cleanest in the first slice, fails here. Tilt mismatch plus these results fits the earlier finding that mismatch stars are mostly false alarms. No new find.
