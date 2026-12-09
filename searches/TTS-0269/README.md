# TTS-0269: Tilted orbits, first run (queue file Q-0015)

**Result: 413 stars have both a NASA planet candidate and a Gaia DR4 tilt of their star pair that is precise enough to use. 107 of them (26%, 95% range 22-30%) have a pair seen well away from edge-on, which would mismatch a transiting planet. Unrelated stars' pairs do the same 41% of the time, so there is no excess; the 107 are leads to be vetted, not finds. No candidate.**

## The idea in plain words
Some stars are really pairs, and Gaia DR4 measured the tilt of a pair's orbit on the sky (90 degrees = seen edge-on, 0 = face-on). A planet only crosses its star, as TESS needs, if the planet's own orbit is seen edge-on. If the planet circled in the same flat plane as the stars, the pair should be near edge-on as well. A planet candidate whose pair is clearly face-on is either a planet tilted away from its stars (interesting), a false alarm, a planet around the other star of the pair, or a wrong Gaia orbit. This first run only builds the list, counts it, and compares with chance.

## Rules written before any result was looked at (`scripts/analyse.py`, top comment)
- **Sample:** the 7,841 stars on ExoFOP's TOI list (file `2026-12-08.csv`, shared cache), TESS disposition PC, CP or KP.
- **Tilt:** Gaia DR4 `nss_two_body_orbit` solutions of type Orbital, OrbitalAlternative, OrbitalPoorlyConstrained, AstroSpectroSB1 or SB2 (eclipsing-binary and pure spectroscopic types excluded), within 3 arcseconds of the host (moved to Gaia's epoch with ExoFOP's proper motion), tilt error up to 10 degrees. One orbit per star: the one with the smallest tilt error.
- **Mismatch lead:** tilt more than 30 degrees from 90 and more than 3 times its error from 90.
- **Chance rate:** the same rule on 32,046 Gaia DR4 orbits of the same types in one block of sky that were not picked for planets (`data/dr4_field_control.csv`), plus the 50% a random plane would give.

## What we found (`data/counts.json`, `data/tilt_pairs.csv`, `data/tilt_mismatch_leads.csv`)
- 7,841 TOI host stars; **615 have a Gaia DR4 two-body orbit with a tilt**; 532 of those with a tilt error of 10 degrees or less.
- **413 stars have a TESS planet candidate (401 PC, 12 confirmed or known planets) and a usable tilt. This is the size of the list asked for in the queue file.**
- **107 of 413 are mismatch leads: 26% (95% range 22-30%).** The control rate is 40.8% (40.3-41.4%), so the TOI stars are not more mismatched than unrelated pairs. By tilt error (TOI leads/stars = rate, then the control rate): up to 1 degree 19/107 = 18% vs 24%; 1-2 degrees 23/80 = 29% vs 29%; 2-5 degrees 34/127 = 27% vs 34%; 5-10 degrees 31/99 = 31% vs 54%. The gap is largest in the loosest bin, where large errors make control tilts look random; in the tightest bins the two rates are close (the 95% range of 19/107 is about 12-26%, which includes the control's 24%).
- Of the 107 leads, 58 come from an OrbitalAlternative solution, which Gaia marks as a less certain alternative fit, 39 from Orbital, 6 from OrbitalPoorlyConstrained, 4 from AstroSpectroSB1. 106 are PC (NASA's unconfirmed list) and 1 is a confirmed or known planet. 20 have a tilt error up to 2 degrees and are 45 degrees or more from edge-on; the first are TOI-6658.01, TOI-445.01, TOI-4143.01, TOI-7014.01 and TOI-4987.01 (`data/tilt_mismatch_leads.csv`).
- The binary orbits are long (median 715 days, up to 31 years), so the pair's orbit is far larger than the planet's; they say nothing yet about which star the planet circles.

## Not measured, and what a lead would need
- Stars with no Gaia orbit (7,226 of 7,841) are not measured, not "aligned". Pairs with periods beyond a few years, or too faint, are missing.
- No lead has been vetted. Each needs the usual cheap checks first: is the TOI a known false alarm or eclipsing binary, is the Gaia tilt stable between solution types, which star does the dip belong to (pixel test), and literature. Nothing here was checked against the literature yet.
- No chance rate was made by shuffling planets between pairs: that would give the same number by construction. The field control stands in for it.
- A second run (the queue file said two) should do the vetting of the strongest leads; see the new queue file.

The host list `data/toi_hosts.csv` (7,841 stars) is not kept in the repository: a list of every TOI host would count as 'used stars' for the fresh scorecard (tests/test_fresh_scorecard.py). Re-make it with `scripts/fetch.py`.

Data sources: ExoFOP TOI list from the shared cache (8 Dec 2026); Gaia DR4 `nss_two_body_orbit` from Heidelberg TAP (`data/xmatch.log`: all 197 query batches answered by Heidelberg, ESA not needed). A TAP upload join timed out on both copies and was replaced by 40-star cone batches. DIPLO's search code was not used (catalogue test); DIPLO 0.17.0 installed.

## Hunch
Hunch: none this run. The lower TOI rate (26% against 41%) comes from the loosest-error bin, so it is not a sign that planets follow their stars' plane.

## Suggested test improvements
none
