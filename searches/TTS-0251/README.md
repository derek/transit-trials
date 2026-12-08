# TTS-0251: wide pairs where both stars already have a Gaia DR4 orbit

**Result: Gaia DR4 holds 186 close, matching pairs where both stars have a solved orbit, against 0.4 on average in 12 shifted-sky controls; of the 14 pairs with five or more claimed stars, 1 holds through the cheap tests and it is already on two published lists, so there is no new five-star candidate.** The pair that started this search (Gaia 2499706292378631040 + 2499706288084200832, from rpinho's Gaia DR4 quintuple write-up) is among the 14. It fails two of our tests and is on no list we read. It stays a lead, an Unconfirmed signal.

## The idea in plain words
Gaia DR4 already lists millions of stars with a solved orbit: each one hides at least one close companion. If two such stars sit side by side, share a distance and move together, the pair is at least four stars. If one of them has two orbits, it is five or more. We built the pairing from Gaia's own tables and ran the identical pairing on shifted skies to see how many matches chance alone gives.

## What was done (`scripts/`, `data/`)
1. `s01_pairs.py`: first star from `nss_multiple_orbits` (16,681 rows), neighbour from `nss_two_body_orbit` (5,668,798 stars) within 30 arcsec, distance within 15%, sideways speed difference under 5 km/s. Twelve control skies (every first-star position shifted 0.25 to 2 degrees) go through the same function. `data/pairing_summary.json`.
2. `s02_fetch.py`: every Gaia DR4 row for the 14 pairs whose first star has two full orbits (`OrbitalAlternativeMultiple`), plus Gaia DR3's orbit table.
3. `s03_tests.py`: cheap tests, thresholds written in the script before the per-pair results were read: separation at least 2.5 arcsec; distances agree within 3 sigma; every claimed orbit shorter than Gaia's 2,008-day span and either well fitted or seen in two kinds of data; no period shared by both stars; the two orbits of the first star pass Mardling and Aarseth (2001) stability (outer mass ratio 0.3 assumed); full 3D speed difference below escape speed (masses from `nss_masses`); under half of the velocity transits needed deblending. A missing value is `unmeasured`. `data/fourteen_tests.csv`.
4. `s04_prior_art.py` (run last): WDS, Tokovinin's Multiple Star Catalog, El-Badry+2021, SB9 and SIMBAD within 15 arcsec of the first star, each with a positive control (Castor, WDS 21179+2630, a field in El-Badry) that must answer first. `data/prior_art.json`.

## What we found
- **Pairs:** 186 on the real sky (113 orbit plus constant extra pull, 59 orbit plus changing pull, 14 two full orbits); controls 0, 2, 0, 1, 0, 0, 1, 0, 0, 0, 0, 1 (mean 0.42, max 2), so about 0.2% of the 186 are chance matches. Not run: pairs where both stars have only one orbit each (four-star candidates).
- **Prior art for all 186:** 50 are on none of WDS, MSC, El-Badry or SB9 (31 + 15 + 4 by type); 16 of those also have no SIMBAD object nearby.
- **The 14 (five or more stars claimed):** 1 holds in every cheap test (Gaia 6426914196162971648, a 703 AU pair at 59 pc, on WDS and MSC: already known); 13 fail or are unsettled. The usual cause is an orbit longer than Gaia's observing span (8 of 13), then neighbour contamination in the velocities, a shared period, a stability fail, or two stars too close (under 2.5 arcsec).
- **The pair that started this** (3.45 arcsec, 131 pc, five stars claimed): passes separation, distance, orbits, stability; fails the 3D bound test (5.0 against escape speed 3.1 km/s) and the velocity contamination test (0.52 and 0.54 of transits deblended). WDS, MSC, El-Badry, SB9: not listed; SIMBAD has one name for it (SDSS J023012.18-010106.8). Our tier: **Unconfirmed signal**.
- **Known-answer check:** recovered the pair above, which was not tuned. Swarm (TTC-0043) is not recovered: its close neighbour has no solved orbit and its second group is 114 arcsec away. The pairing needs a wider ring and a "high wobble score" neighbour to catch it.

## Not measured
- Our own refit of Gaia's per-visit positions for any of the 14 (needs the epoch-astrometry bulk files; one star at a time).
- Four-star pairs (one orbit each) from the 5.7 million two-body table.
- TESS eclipses for the 14.
- Verdicts table: its rows are keyed by TIC id and these stars have none resolved, so none were written.

## Hunch
Hunch (not a finding): pairs whose first star has an orbit plus a constant or changing pull (172 of the 186) are the larger group of five-star candidates once their extra star is found. Test: refit their per-visit positions for the extra orbit.

## Suggested test improvements
1. DIPLO or blindkit: a wide-pair finder over the NSS tables with a shifted-sky control, as `s01_pairs.py` does (seen once; not yet a recurring weakness).
2. The pairing ring (30 arcsec) is too small for Swarm's 114 arcsec group; widening it needs a stronger distance and motion cut to keep controls near zero.

## Sources
Gaia DR4 and DR3 tables from the ESA Gaia archive (TAP, 7-8 Dec 2026; the Heidelberg copy was the fallback and was not needed); WDS, MSC, El-Badry and SB9 through the VizieR Harvard copy (Strasbourg returned 404); SIMBAD Harvard copy (Strasbourg 404). Write-up by Claude (Sonnet 5.5).
